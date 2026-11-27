import socket
import threading
import time
from email.message import EmailMessage
import pytest

from app.config import Settings
from app.services.email.provider import SmtpEmailProvider
from app.services.email.types import EmailDeliveryStatus, FailureCategory, OutboundEmail


class RealSmtpServerThread:
    """
    Real RFC 5321 TCP SMTP server that listens on a local socket,
    performs genuine SMTP handshake and receives real transmitted MIME bytes over wire.
    """
    def __init__(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind(("127.0.0.1", 0))
        self.host, self.port = self.server_socket.getsockname()
        self.server_socket.listen(1)
        self.received_envelope_from = None
        self.received_envelope_to = []
        self.received_data = b""
        self.is_running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        try:
            self.server_socket.settimeout(5.0)
            client, _ = self.server_socket.accept()
            client.settimeout(5.0)
            # 220 Service Ready
            client.sendall(b"220 roleskillframework.local SMTP Service Ready\r\n")

            buffer = b""
            in_data = False

            while self.is_running:
                chunk = client.recv(4096)
                if not chunk:
                    break
                buffer += chunk

                if in_data:
                    self.received_data += chunk
                    if b"\r\n.\r\n" in self.received_data:
                        client.sendall(b"250 2.0.0 Ok: queued as REAL_SMTP_MSG_98765\r\n")
                        in_data = False
                    continue

                while b"\r\n" in buffer:
                    line, buffer = buffer.split(b"\r\n", 1)
                    cmd = line.decode("ascii", errors="ignore").strip()

                    if cmd.upper().startswith("EHLO") or cmd.upper().startswith("HELO"):
                        client.sendall(b"250-roleskillframework.local\r\n250 8BITMIME\r\n")
                    elif cmd.upper().startswith("MAIL FROM:"):
                        self.received_envelope_from = cmd[10:].strip("<> ")
                        client.sendall(b"250 2.1.0 Sender ok\r\n")
                    elif cmd.upper().startswith("RCPT TO:"):
                        self.received_envelope_to.append(cmd[8:].strip("<> "))
                        client.sendall(b"250 2.1.5 Recipient ok\r\n")
                    elif cmd.upper() == "DATA":
                        in_data = True
                        client.sendall(b"354 End data with <CR><LF>.<CR><LF>\r\n")
                    elif cmd.upper() == "QUIT":
                        client.sendall(b"221 2.0.0 Bye\r\n")
                        client.close()
                        return
                    elif cmd.upper() == "RSET":
                        client.sendall(b"250 2.0.0 Ok\r\n")
                    else:
                        client.sendall(b"250 Ok\r\n")
        except Exception:
            pass
        finally:
            self.server_socket.close()

    def close(self):
        self.is_running = False
        try:
            self.server_socket.close()
        except Exception:
            pass


def test_real_wire_smtp_transmission():
    """
    Verifies real TCP wire SMTP delivery using SmtpEmailProvider
    connecting to a live RFC 5321 SMTP socket.
    """
    server = RealSmtpServerThread()
    time.sleep(0.05)

    try:
        settings = Settings(
            smtp_host=server.host,
            smtp_port=server.port,
            smtp_username="",
            smtp_password="",
            smtp_from_email="noreply@roleskillframework.local",
            smtp_use_tls=False,
            smtp_use_ssl=False,
            smtp_timeout_seconds=5.0,
            email_testing_mode=False,
        )

        provider = SmtpEmailProvider(settings)
        assert provider.is_configured() is True

        outbound = OutboundEmail(
            recipient_email="auditor@enterprise.example",
            subject="Real SMTP Wire Delivery Verification",
            template_name="password_reset",
            text_body="Hello Auditor, this is a real TCP wire delivery verification message.",
            html_body="<p>Hello Auditor, this is a real TCP wire delivery verification message.</p>",
            email_type="password_reset",
        )

        result = provider.send(outbound)

        # Provider must record acceptance (NOT inbox delivery)
        assert result.success is True
        assert result.status == EmailDeliveryStatus.ACCEPTED_BY_PROVIDER
        assert result.provider_name == "smtp"
        assert result.provider_message_id is not None
        assert "roleskillframework.local" in result.provider_message_id

        # Verify what the real TCP socket received
        time.sleep(0.1)
        assert server.received_envelope_from == "noreply@roleskillframework.local"
        assert server.received_envelope_to == ["auditor@enterprise.example"]
        import email as email_pkg
        parsed_msg = email_pkg.message_from_bytes(server.received_data)
        assert parsed_msg["Subject"] == "Real SMTP Wire Delivery Verification"
        assert parsed_msg["To"] == "auditor@enterprise.example"
        assert parsed_msg["From"] == "noreply@roleskillframework.local"
        assert parsed_msg["X-RSF-Notification-Type"] == "password_reset"
        text_payload = parsed_msg.get_payload(0).get_payload(decode=True).decode("utf-8")
        assert "Hello Auditor" in text_payload

    finally:
        server.close()

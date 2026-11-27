from __future__ import annotations

import html
from typing import Any


def _base_html_wrapper(title: str, body_content: str, app_name: str = "Role Skill Framework") -> str:
    escaped_title = html.escape(title)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escaped_title}</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.6;
      color: #1e293b;
      background-color: #f8fafc;
      margin: 0;
      padding: 0;
    }}
    .container {{
      max-width: 600px;
      margin: 24px auto;
      padding: 24px;
      background: #ffffff;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
    }}
    .header {{
      border-bottom: 1px solid #e2e8f0;
      padding-bottom: 16px;
      margin-bottom: 20px;
    }}
    .header h2 {{
      color: #0f172a;
      margin: 0;
      font-size: 20px;
    }}
    .btn {{
      display: inline-block;
      background-color: #4f46e5;
      color: #ffffff !important;
      text-decoration: none;
      padding: 12px 24px;
      border-radius: 6px;
      font-weight: 600;
      font-size: 14px;
      margin: 18px 0;
    }}
    .footer {{
      margin-top: 32px;
      padding-top: 16px;
      border-top: 1px solid #f1f5f9;
      font-size: 12px;
      color: #64748b;
    }}
    .alert-box {{
      background: #fffbeb;
      border-left: 4px solid #f59e0b;
      padding: 12px;
      margin: 16px 0;
      font-size: 13px;
      color: #92400e;
    }}
    .code-box {{
      background: #f1f5f9;
      padding: 8px 12px;
      font-family: monospace;
      font-size: 13px;
      border-radius: 4px;
      word-break: break-all;
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h2>{app_name}</h2>
    </div>
    <div class="content">
      {body_content}
    </div>
    <div class="footer">
      <p>This is an automated notification from {app_name}. Please do not reply directly to this email.</p>
    </div>
  </div>
</body>
</html>"""


def render_template(template_name: str, context: dict[str, Any]) -> tuple[str, str, str]:
    """
    Renders (subject, text_body, html_body) for a given template.
    """
    app_name = context.get("app_name", "Role Skill Framework")
    user_name = context.get("user_name", "User")
    escaped_user = html.escape(str(user_name))

    if template_name == "password_reset":
        reset_link = context.get("reset_link", "")
        expires_minutes = context.get("expires_minutes", 20)
        subject = f"Password Reset Request — {app_name}"

        text_body = f"""Hello {user_name},

We received a request to reset the password for your {app_name} account.

To reset your password, visit the following link:
{reset_link}

This link is single-use and will expire in {expires_minutes} minutes.

If you did not request a password reset, you can safely ignore this email. Your current password remains secure.

Security notice: Never share this link with anyone.
"""
        html_content = f"""
<p>Hello {escaped_user},</p>
<p>We received a request to reset the password for your {app_name} account.</p>
<p>Click the button below to choose a new password:</p>
<p><a href="{html.escape(reset_link)}" class="btn" target="_blank" rel="noopener noreferrer">Reset Password</a></p>
<p>Or paste this URL into your browser:</p>
<div class="code-box">{html.escape(reset_link)}</div>
<p>This link is <strong>single-use</strong> and will expire in <strong>{expires_minutes} minutes</strong>.</p>
<div class="alert-box">
  If you did not request this password reset, please disregard this email. Your account is safe and no changes have been made.
</div>
"""
        return subject, text_body, _base_html_wrapper(subject, html_content, app_name)

    elif template_name in ("email_verification", "resend_verification"):
        verify_link = context.get("verify_link", "")
        subject = f"Verify your email address — {app_name}"
        text_body = f"""Hello {user_name},

Thank you for registering with {app_name}. Please verify your email address by opening the link below:
{verify_link}

If you did not create this account, please ignore this email.
"""
        html_content = f"""
<p>Hello {escaped_user},</p>
<p>Thank you for registering with {app_name}. Please verify your email address by clicking the link below:</p>
<p><a href="{html.escape(verify_link)}" class="btn" target="_blank" rel="noopener noreferrer">Verify Email Address</a></p>
<div class="code-box">{html.escape(verify_link)}</div>
<p>If you did not create this account, no further action is required.</p>
"""
        return subject, text_body, _base_html_wrapper(subject, html_content, app_name)

    elif template_name == "password_changed":
        changed_at = context.get("changed_at", "recently")
        ip_address = context.get("ip_address", "Unknown IP")
        subject = f"Security Alert: Your password was changed — {app_name}"
        text_body = f"""Hello {user_name},

This email confirms that the password for your {app_name} account was changed at {changed_at} (IP: {ip_address}).

If you performed this action, no further steps are needed.

IMPORTANT: If you did not change your password, your account may have been compromised. Please contact your system administrator or security team immediately.
"""
        html_content = f"""
<p>Hello {escaped_user},</p>
<p>This is a security alert to confirm that the password for your {app_name} account was changed at <strong>{html.escape(str(changed_at))}</strong>.</p>
<p>IP Address: <code>{html.escape(str(ip_address))}</code></p>
<p>If you made this change, you can safely ignore this message.</p>
<div class="alert-box">
  <strong>Didn't make this change?</strong><br>
  If you did not authorize this password update, please contact your organization administrator or security team immediately.
</div>
"""
        return subject, text_body, _base_html_wrapper(subject, html_content, app_name)

    elif template_name == "email_change":
        verify_link = context.get("verify_link", "")
        new_email = context.get("new_email", "")
        subject = f"Confirm Email Address Change — {app_name}"
        text_body = f"""Hello {user_name},

You requested to change your account email address to {new_email}.
To confirm and activate this new address, visit:
{verify_link}

If you did not request this change, please contact support immediately.
"""
        html_content = f"""
<p>Hello {escaped_user},</p>
<p>You requested to update your {app_name} login email to <strong>{html.escape(new_email)}</strong>.</p>
<p>To confirm this change, please click below:</p>
<p><a href="{html.escape(verify_link)}" class="btn" target="_blank" rel="noopener noreferrer">Confirm New Email</a></p>
<div class="code-box">{html.escape(verify_link)}</div>
<p>If you did not request this update, please contact your administrator immediately.</p>
"""
        return subject, text_body, _base_html_wrapper(subject, html_content, app_name)

    elif template_name in ("account_invitation", "manager_employee_invitation"):
        inviter_name = context.get("inviter_name", "An administrator")
        company_name = context.get("company_name", "your organisation")
        role = context.get("role", "member")
        invite_link = context.get("invite_link", "")
        subject = f"Invitation to join {company_name} on {app_name}"
        text_body = f"""Hello {user_name},

{inviter_name} has invited you to join {company_name} as a {role} on {app_name}.

To accept your invitation and activate your account, click the link below:
{invite_link}
"""
        html_content = f"""
<p>Hello {escaped_user},</p>
<p><strong>{html.escape(str(inviter_name))}</strong> has invited you to join <strong>{html.escape(str(company_name))}</strong> as a <strong>{html.escape(str(role))}</strong> on {app_name}.</p>
<p>Click below to complete your setup:</p>
<p><a href="{html.escape(invite_link)}" class="btn" target="_blank" rel="noopener noreferrer">Accept Invitation</a></p>
<div class="code-box">{html.escape(invite_link)}</div>
"""
        return subject, text_body, _base_html_wrapper(subject, html_content, app_name)

    elif template_name == "approval_notification":
        proposal_title = context.get("title", "Role-Skill Proposal")
        status = context.get("status", "Updated")
        action_url = context.get("action_url", "")
        subject = f"Update on {proposal_title}: {status} — {app_name}"
        text_body = f"""Hello {user_name},

There has been an update regarding: {proposal_title}.
Status: {status}

View details here:
{action_url}
"""
        html_content = f"""
<p>Hello {escaped_user},</p>
<p>An update has occurred for <strong>{html.escape(str(proposal_title))}</strong>.</p>
<p>Status: <strong>{html.escape(str(status))}</strong></p>
{f'<p><a href="{html.escape(action_url)}" class="btn">View in Application</a></p>' if action_url else ''}
"""
        return subject, text_body, _base_html_wrapper(subject, html_content, app_name)

    elif template_name == "assessment_notification":
        assessment_title = context.get("title", "Skill Assessment")
        action_url = context.get("action_url", "")
        subject = f"Assessment Notification: {assessment_title} — {app_name}"
        text_body = f"""Hello {user_name},

You have a notification regarding your assessment: {assessment_title}.
Link: {action_url}
"""
        html_content = f"""
<p>Hello {escaped_user},</p>
<p>You have a notification regarding your assessment: <strong>{html.escape(str(assessment_title))}</strong>.</p>
{f'<p><a href="{html.escape(action_url)}" class="btn">Open Assessment</a></p>' if action_url else ''}
"""
        return subject, text_body, _base_html_wrapper(subject, html_content, app_name)

    else:
        subject = context.get("subject", f"Notification from {app_name}")
        message = context.get("message", "")
        text_body = f"Hello {user_name},\n\n{message}\n"
        html_content = f"<p>Hello {escaped_user},</p><p>{html.escape(str(message))}</p>"
        return subject, text_body, _base_html_wrapper(subject, html_content, app_name)

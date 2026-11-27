"""Bounded, local CV parsing. No macros, scripts, attachments, or remote links run."""
import io
from pathlib import PurePath
from zipfile import ZipFile, BadZipFile
from xml.etree import ElementTree

MAX_CV_BYTES = 5 * 1024 * 1024


def extract_cv_text(filename: str, data: bytes) -> str:
    if not data or len(data) > MAX_CV_BYTES:
        raise ValueError("CV must be nonempty and no larger than 5 MB")
    suffix = PurePath(filename).suffix.lower()
    try:
        if suffix == ".pdf" and data.startswith(b"%PDF-"):
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted or len(reader.pages) > 100:
                raise ValueError("Encrypted PDFs and PDFs over 100 pages are not supported")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        elif suffix == ".docx" and data.startswith(b"PK"):
            with ZipFile(io.BytesIO(data)) as archive:
                entries = archive.infolist()
                if len(entries) > 1000 or sum(entry.file_size for entry in entries) > 10 * 1024 * 1024:
                    raise ValueError("DOCX expanded contents exceed limits")
                if any("vbaproject" in entry.filename.lower() for entry in entries):
                    raise ValueError("Macro content is not supported")
                xml = archive.read("word/document.xml")
                if b"<!DOCTYPE" in xml.upper() or b"<!ENTITY" in xml.upper():
                    raise ValueError("XML declarations are not supported")
                root = ElementTree.fromstring(xml)
                text = " ".join(root.itertext())
        else:
            raise ValueError("Upload a valid PDF or DOCX CV")
    except (BadZipFile, KeyError, ElementTree.ParseError) as exc:
        raise ValueError("Invalid CV document") from exc
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to parse CV document") from exc
    if not text.strip():
        raise ValueError("No text found; provide a text PDF or DOCX")
    if len(text) > 250_000:
        raise ValueError("CV text exceeds extraction limit")
    return text

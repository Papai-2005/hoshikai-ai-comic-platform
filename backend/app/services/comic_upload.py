import uuid
from pathlib import Path

from fastapi import UploadFile


MAX_UPLOAD_SIZE = 25 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024

ALLOWED_FORMATS = {
    ".pdf": {
        "file_type": "pdf",
        "mime_type": "application/pdf",
        "signature": lambda data: data.startswith(b"%PDF-"),
    },
    ".jpg": {
        "file_type": "image",
        "mime_type": "image/jpeg",
        "signature": lambda data: data.startswith(b"\xff\xd8\xff"),
    },
    ".jpeg": {
        "file_type": "image",
        "mime_type": "image/jpeg",
        "signature": lambda data: data.startswith(b"\xff\xd8\xff"),
    },
    ".png": {
        "file_type": "image",
        "mime_type": "image/png",
        "signature": lambda data: data.startswith(
            b"\x89PNG\r\n\x1a\n"
        ),
    },
    ".webp": {
        "file_type": "image",
        "mime_type": "image/webp",
        "signature": lambda data: (
            len(data) >= 12
            and data[:4] == b"RIFF"
            and data[8:12] == b"WEBP"
        ),
    },
}


class ComicUploadError(Exception):
    """Raised when an uploaded comic file is invalid."""


async def save_comic_upload(
    upload_file: UploadFile,
    upload_root: Path,
) -> dict:
    """Validate and save an uploaded comic using a unique filename."""

    original_filename = upload_file.filename

    if not original_filename:
        raise ComicUploadError("A filename is required.")

    # Normalize Windows and Unix path separators before extracting the name.
    safe_original_filename = Path(
        original_filename.replace("\\", "/")
    ).name

    if (
        not safe_original_filename
        or safe_original_filename in {".", ".."}
        or "\x00" in safe_original_filename
    ):
        raise ComicUploadError("Invalid filename.")

    if len(safe_original_filename) > 255:
        raise ComicUploadError("Filename must be 255 characters or fewer.")

    extension = Path(safe_original_filename).suffix.lower()
    format_info = ALLOWED_FORMATS.get(extension)

    if format_info is None:
        raise ComicUploadError(
            "Unsupported file format. Upload PDF, JPG, PNG, or WebP."
        )

    declared_mime = upload_file.content_type

    if declared_mime and declared_mime != format_info["mime_type"]:
        raise ComicUploadError(
            "The declared file type does not match its extension."
        )

    upload_root = Path(upload_root)
    upload_root.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4().hex}{extension}"
    destination = upload_root / stored_filename
    temporary_path = upload_root / f"{stored_filename}.part"

    total_size = 0
    file_signature = b""

    try:
        with temporary_path.open("wb") as output_file:
            while True:
                chunk = await upload_file.read(CHUNK_SIZE)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_UPLOAD_SIZE:
                    raise ComicUploadError(
                        "File exceeds the maximum upload size of 25 MB."
                    )

                if len(file_signature) < 12:
                    needed = 12 - len(file_signature)
                    file_signature += chunk[:needed]

                output_file.write(chunk)

        if total_size == 0:
            raise ComicUploadError("The uploaded file is empty.")

        if not format_info["signature"](file_signature):
            raise ComicUploadError(
                "The file contents do not match the selected file format."
            )

        temporary_path.replace(destination)

        return {
            "title": Path(safe_original_filename).stem[:255],
            "original_filename": safe_original_filename,
            "stored_filename": stored_filename,
            "storage_path": str(destination.resolve()),
            "file_type": format_info["file_type"],
            "mime_type": format_info["mime_type"],
            "file_size_bytes": total_size,
        }

    except Exception:
        temporary_path.unlink(missing_ok=True)
        destination.unlink(missing_ok=True)
        raise

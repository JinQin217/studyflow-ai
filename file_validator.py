import io
import zipfile

from pathlib import Path


ALLOWED_EXTENSIONS = {".pdf", ".pptx", ".txt"}

MAX_FILE_SIZE = 25 * 1024 * 1024


class FileValidationError(ValueError):

    pass


def validate_file(uploaded_file):

    extension = Path(uploaded_file.name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise FileValidationError(
            "Unsupported file format. "
            "Please upload a PDF, PPTX, or TXT file."
        )

    content = uploaded_file.getvalue()

    if not content:

        raise FileValidationError(
            "The uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE:

        raise FileValidationError(
            "The file exceeds the 25 MB size limit."
        )

    if extension == ".pdf":

        if b"%PDF-" not in content[:1024]:

            raise FileValidationError(
                "Invalid PDF file."
            )

    elif extension == ".pptx":

        try:

            with zipfile.ZipFile(io.BytesIO(content)) as archive:

                names = archive.namelist()

                if "ppt/presentation.xml" not in names:

                    raise FileValidationError(
                        "Invalid PowerPoint file."
                    )

                uncompressed_size = sum(
                    item.file_size
                    for item in archive.infolist()
                )

                if uncompressed_size > 100 * 1024 * 1024:

                    raise FileValidationError(
                        "The PowerPoint file is too large "
                        "after decompression."
                    )

        except zipfile.BadZipFile:

            raise FileValidationError(
                "Invalid or corrupted PowerPoint file."
            )

    elif extension == ".txt":

        try:

            content.decode("utf-8")

        except UnicodeDecodeError:

            raise FileValidationError(
                "Please upload a UTF-8 encoded text file."
            )

    return True
import io
import pytest

import file_validator

from file_validator import (
    validate_file,
    FileValidationError
)


class MockFile(io.BytesIO):

    def __init__(self, content, name):

        super().__init__(content)

        self.name = name


def test_valid_txt():

    file = MockFile(
        b"Biology notes",
        "biology.txt"
    )

    assert validate_file(file) is True


def test_empty_file():

    file = MockFile(b"", "empty.txt")

    with pytest.raises(FileValidationError):

        validate_file(file)


def test_invalid_extension():

    file = MockFile(b"test", "file.exe")

    with pytest.raises(FileValidationError):

        validate_file(file)


def test_invalid_pdf():

    file = MockFile(b"Not a PDF", "fake.pdf")

    with pytest.raises(FileValidationError):

        validate_file(file)


def test_invalid_pptx():

    file = MockFile(b"Not a PPTX", "fake.pptx")

    with pytest.raises(FileValidationError):

        validate_file(file)


def test_oversized_file(monkeypatch):

    monkeypatch.setattr(
        file_validator,
        "MAX_FILE_SIZE",
        10
    )

    file = MockFile(
        b"a" * 20,
        "large.txt"
    )

    with pytest.raises(FileValidationError):

        validate_file(file)
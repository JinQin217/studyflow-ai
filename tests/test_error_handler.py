import pytest

from error_handler import get_error_message


class MockAPIError(Exception):

    def __init__(self, code):

        self.code = code


@pytest.mark.parametrize(
    "code, expected",
    [
        (429, "quota"),
        (401, "authentication"),
        (403, "permission"),
        (404, "unavailable"),
        (503, "temporarily unavailable")
    ]
)
def test_api_errors(code, expected):

    error = MockAPIError(code)

    message = get_error_message(error)

    assert expected in message.lower()


def test_document_error():

    error = ValueError("Invalid PDF file")

    message = get_error_message(
        error,
        context="document"
    )

    assert "unable to load" in message.lower()


def test_unknown_error():

    error = Exception("Internal service details")

    message = get_error_message(error)

    assert "something went wrong" in message.lower()

    assert "Internal service details" not in message
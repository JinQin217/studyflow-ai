def get_error_message(error, context="ai"):

    code = getattr(error, "code", None)

    if code is None:

        code = getattr(error, "status_code", None)

    try:

        code = int(code)

    except (TypeError, ValueError):

        code = None

    if context == "ai":

        if code == 429:

            return (
                "API rate limit or quota reached. "
                "Please try again later."
            )

        if code in [401, 403]:

            return (
                "API authentication or permission failed. "
                "Please check your Gemini API configuration."
            )

        if code == 404:

            return (
                "The selected AI model is unavailable. "
                "Please check the model configuration."
            )

        if code in [500, 502, 503, 504]:

            return (
                "The AI service is temporarily unavailable. "
                "Please try again later."
            )

    if isinstance(error, TimeoutError):

        return (
            "The request timed out. "
            "Please try again."
        )

    if isinstance(error, ConnectionError):

        return (
            "Unable to connect. "
            "Please check your internet connection."
        )

    if context == "document":

        return (
            "Unable to load the document. "
            "Please check the file or try another document."
        )

    if context == "database":

        return (
            "Unable to access your saved learning data. "
            "Please try again."
        )

    return (
        "Something went wrong. "
        "Please try again."
    )
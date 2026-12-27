from datetime import date, timedelta

INTERVALS = [1, 3, 7, 14, 30]

def schedule_review(record, rating, today= None):

    if today is None:
        today = date.today()

    if record is None:
        record = {}

    level = record.get("level", 0)

    review_count = record.get("review_count", 0)

    if rating == "Again":

        interval = 0
        level = 0

    elif rating == "Hard":

        interval = 1

    elif rating == "Good":

        interval = INTERVALS[level]

        level = min(
            level + 1,
            len(INTERVALS) - 1
        )

    elif rating == "Easy":

        interval = INTERVALS[
            min(level + 1, len(INTERVALS) - 1)
        ]

        level = min(
            level + 2,
            len(INTERVALS) - 1
        )

    else:

        raise ValueError("Invalid review rating.")

    next_review = today + timedelta(days=interval)

    return {
        "level": level,
        "interval": interval,
        "review_count": review_count + 1,
        "last_reviewed": today.isoformat(),
        "next_review": next_review.isoformat()
    }

def get_due_cards(
    flashcards,
    review_records,
    today=None
):

    if today is None:
        today = date.today()

    due_cards = []

    for index in range(len(flashcards)):

        record = review_records.get(str(index))

        if record is None:

            due_cards.append(index)

        else:

            next_review = date.fromisoformat(
                record["next_review"]
            )

            if next_review <= today:

                due_cards.append(index)

    return due_cards
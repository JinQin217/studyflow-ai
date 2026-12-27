from database import list_documents, load_study_state
from spaced_repetition import get_due_cards

def get_document_statistics(document_id):

    state = load_study_state(document_id) or {}

    messages = state.get("messages", [])
    study_notes = state.get("study_notes", "")
    quiz = state.get("quiz", [])
    quiz_answers = state.get("quiz_answers")
    flashcards = state.get("flashcards", [])
    mastered_cards = state.get("mastered_cards", [])
    review_records = state.get("review_records", {})

    total_questions = 0
    correct_answers = 0

    if quiz and quiz_answers is not None:

        for question, answer in zip(quiz, quiz_answers):

            total_questions += 1

            if answer == question["correct_answer"]:
                correct_answers += 1

    total_flashcards = len(flashcards)
    mastered = len(mastered_cards)

    due_cards = get_due_cards(
        flashcards,
        review_records
    )

    return {
        "questions_asked": sum(
            message["role"] == "user"
            for message in messages
        ),
        "has_notes": bool(study_notes),
        "total_questions": total_questions,
        "correct_answers": correct_answers,
        "total_flashcards": total_flashcards,
        "mastered_cards": mastered,
        "due_cards": len(due_cards)
    }

def get_dashboard_statistics():

    documents = list_documents()

    statistics = {
        "total_documents": len(documents),
        "questions_asked": 0,
        "documents_with_notes": 0,
        "total_questions": 0,
        "correct_answers": 0,
        "total_flashcards": 0,
        "mastered_cards": 0,
        "due_cards": 0
    }

    for document_id, filename, created_at in documents:

        data = get_document_statistics(document_id)

        statistics["questions_asked"] += data["questions_asked"]
        statistics["documents_with_notes"] += int(data["has_notes"])
        statistics["total_questions"] += data["total_questions"]
        statistics["correct_answers"] += data["correct_answers"]
        statistics["total_flashcards"] += data["total_flashcards"]
        statistics["mastered_cards"] += data["mastered_cards"]
        statistics["due_cards"] += data["due_cards"]

    if statistics["total_questions"] > 0:

        statistics["quiz_accuracy"] = (
            statistics["correct_answers"]
            / statistics["total_questions"]
            * 100
        )

    else:
        statistics["quiz_accuracy"] = 0

    if statistics["total_flashcards"] > 0:

        statistics["mastery_rate"] = (
            statistics["mastered_cards"]
            / statistics["total_flashcards"]
            * 100
        )

    else:
        statistics["mastery_rate"] = 0

    return statistics

def get_quiz_statistics(history):

    if not history:

        return {
            "total_attempts": 0,
            "average_accuracy": 0,
            "best_accuracy": 0,
            "latest_accuracy": 0
        }

    accuracies = []

    for record in history:

        total_questions = record[3]
        correct_answers = record[4]

        accuracy = (
            correct_answers / total_questions * 100
        )

        accuracies.append(accuracy)

    return {
        "total_attempts": len(history),
        "average_accuracy": (
            sum(accuracies) / len(accuracies)
        ),
        "best_accuracy": max(accuracies),
        "latest_accuracy": accuracies[0]
    }
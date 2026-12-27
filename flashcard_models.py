from pydantic import BaseModel

class Flashcard(BaseModel):

    front: str
    back: str

class FlashcardDeck(BaseModel):

    flashcards: list[Flashcard]
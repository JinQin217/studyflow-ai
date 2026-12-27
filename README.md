# StudyFlow AI

An AI-powered learning assistant that transforms study
materials into interactive learning experiences.

StudyFlow AI helps students understand course materials,
generate personalized study notes, practice quizzes,
review flashcards, and track their learning progress.

## Features

- Document Library — Upload and manage PDF, PPTX,
  and TXT study materials.
- AI Tutor — Ask questions about uploaded documents.
- Retrieval-Augmented Generation (RAG) — Retrieve
  relevant document passages using vector similarity.
- Study Notes — Generate structured notes with
  customizable language and detail level.
- Quiz Generator — Create interactive quizzes with
  automatic grading and explanations.
- Flashcards — Review concepts using a spaced
  repetition scheduling system.
- Learning Dashboard — Track quiz performance,
  flashcard mastery, and review progress.
- Persistent Storage — Save learning records locally
  using SQLite.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web interface |
| Google Gemini API | AI generation and embeddings |
| NumPy | Vector similarity and retrieval |
| SQLite | Persistent data storage |
| PyMuPDF | PDF text extraction |
| python-pptx | PowerPoint text extraction |
| Pydantic | Structured data validation |
| pytest | Automated testing |

## System Architecture

```mermaid
flowchart TD
    A[Streamlit UI] --> B[Document Processing]
    A --> C[Learning Tools]
    A --> D[Learning Dashboard]

    B --> E[Text Extraction]
    E --> F[Text Chunking]
    F --> G[Vector Embeddings]

    G --> H[RAG Engine]
    H --> I[Gemini API]

    C --> I
    C --> J[Spaced Repetition]
    C --> K[SQLite Database]
    D --> K
```

## Getting Started

### Prerequisites

- Python 3.13
- Git
- Gemini API key

### Installation

Clone this repository:

```bash
git clone https://github.com/YOUR_USERNAME/studyflow-ai.git
cd studyflow-ai
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### Environment Configuration

Create a `.env` file using `.env.example`
as a template:

```dotenv
GEMINI_API_KEY=your_api_key_here
```

### Run the Application

```bash
streamlit run app.py
```

## Project Structure

```text
studyflow-ai/
├── app.py
├── views/
├── tests/
├── .streamlit/
├── ai_service.py
├── database.py
├── dashboard.py
├── document_processor.py
├── rag_engine.py
├── spaced_repetition.py
├── study_state.py
├── file_validator.py
├── error_handler.py
├── requirements.txt
└── requirements-dev.txt
```

## Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run automated tests:

```bash
python -m pytest tests -v
```

Test coverage includes:

- Document extraction
- Database operations
- Spaced repetition scheduling
- Learning analytics
- RAG retrieval
- Streamlit navigation and flashcard interactions
- File validation
- Error handling

## Privacy and Limitations

StudyFlow AI is currently designed as a local,
single-user application.

Learning records are stored in a local SQLite
database. AI features send relevant study content
to the configured Gemini API.

Do not upload sensitive or confidential materials.

Scanned PDFs and image-based documents may require
OCR, which is not currently supported.

## Future Improvements

- User authentication and isolated learning records
- Cloud deployment
- OCR support
- Semantic search across multiple documents
- Mobile-friendly interface improvements
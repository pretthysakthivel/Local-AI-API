# Local-AI-API
Local AI-Powered CRUD API using FastAPI, Ollama and systemd.
# Local AI-Powered CRUD API

## Student Name
S.Pretthy

## Project Description
A FastAPI backend that manages notes using SQLite and
answers questions through a local Llama model with Ollama.
The application runs as a Linux systemd service.

## Technologies
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Ollama
- Llama 3.2
- systemd

## Installation
Create a virtual environment and install dependencies.

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt


## API Endpoints

| Method | Endpoint |
|---|---|
| GET | /health |
| POST | /notes |
| GET | /notes |
| GET | /notes/{note_id} |
| PUT | /notes/{note_id} |
| DELETE | /notes/{note_id} |
| POST | /ai/ask |
| GET | /ai/history |

## AI Model
Llama 3.2 1B was chosen for its relatively small size
and suitability for local testing.








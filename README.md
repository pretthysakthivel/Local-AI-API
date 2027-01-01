# Local-AI-API
Local AI-Powered CRUD API using FastAPI, Ollama and systemd.
# Local AI-Powered CRUD API

## Student Name
Your Name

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

## Run the API

    uvicorn app.main:app --port 8000

Open http://localhost:8000/docs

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

## Linux Service
See local-ai-api.service for the systemd configuration.
Add your service installation steps here.

## Screenshots

### 1. Ollama
![Ollama](screenshots/01-ollama.png)

### 2. CRUD API
![CRUD](screenshots/02-crud.png)

### 3. AI History
![AI History](screenshots/03-ai-history.png)

### 4. Service Status
![Service Status](screenshots/04-service-status.png)

### 5. Service Logs
![Service Logs](screenshots/05-service-logs.png)

## Challenges and Solutions
Describe a problem you actually encountered and how
you solved it.

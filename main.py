from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import Session
from swagger_ui_bundle import swagger_ui_path

from . import ai, models, schemas
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Local AI-Powered CRUD API",
    description="Persistent notes and local Llama question history through Ollama.",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)
# The bundled Swagger UI supports OpenAPI 3.0.
app.openapi_version = "3.0.3"
app.mount("/swagger-assets", StaticFiles(directory=str(swagger_ui_path)), name="swagger-assets")


@app.get("/docs", include_in_schema=False)
def docs():
    return HTMLResponse("""<!doctype html>
<html><head><title>Local AI API - Swagger UI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="/swagger-assets/swagger-ui.css">
<link rel="icon" href="/swagger-assets/favicon-32x32.png"></head>
<body><div id="swagger-ui"></div>
<script src="/swagger-assets/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url:'/openapi.json', dom_id:'#swagger-ui',
presets:[SwaggerUIBundle.presets.apis], layout:'BaseLayout', deepLinking:true});</script>
</body></html>""")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "index.html")


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


def find_note(note_id: int, db: Session) -> models.Note:
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.post("/notes", response_model=schemas.NoteOut, status_code=201, tags=["Notes"])
def create_note(data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = models.Note(**data.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.get("/notes", response_model=list[schemas.NoteOut], tags=["Notes"])
def list_notes(db: Session = Depends(get_db)):
    return db.scalars(select(models.Note).order_by(models.Note.id)).all()


@app.get("/notes/{note_id}", response_model=schemas.NoteOut, tags=["Notes"])
def get_note(note_id: int, db: Session = Depends(get_db)):
    return find_note(note_id, db)


@app.put("/notes/{note_id}", response_model=schemas.NoteOut, tags=["Notes"])
def update_note(note_id: int, data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = find_note(note_id, db)
    note.title = data.title
    note.content = data.content
    db.commit()
    db.refresh(note)
    return note


@app.delete("/notes/{note_id}", status_code=204, tags=["Notes"])
def delete_note(note_id: int, db: Session = Depends(get_db)):
    db.delete(find_note(note_id, db))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/ai/ask", response_model=schemas.QAOut, tags=["Local AI"])
def ask_question(data: schemas.Question, db: Session = Depends(get_db)):
    try:
        answer = ai.ask_model(data.question)
    except ai.OllamaError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    entry = models.QAHistory(question=data.question, answer=answer)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@app.get("/ai/history", response_model=list[schemas.QAOut], tags=["Local AI"])
def history(db: Session = Depends(get_db)):
    return db.scalars(select(models.QAHistory).order_by(models.QAHistory.id.desc())).all()

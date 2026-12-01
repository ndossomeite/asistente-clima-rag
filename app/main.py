import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app import datos
from app.llm import LLMClient, LLMError, OllamaClient
from app.rag import answer
from app.retrieval import BM25Index, load_chunks

BASE = Path(__file__).resolve().parent.parent


class Pregunta(BaseModel):
    pregunta: str = Field(min_length=3, max_length=500)


def create_app(index: BM25Index | None = None, llm: LLMClient | None = None,
               csv_path: Path | None = None) -> FastAPI:
    app = FastAPI(title="Asistente clima RAG")
    idx = index or BM25Index(load_chunks(BASE / "docs"))
    client = llm or OllamaClient()
    csv_file = csv_path or Path(os.getenv("DATOS_CSV", BASE / "data" / "ejemplo_sintetico.csv"))

    @app.get("/", include_in_schema=False)
    def inicio():
        return FileResponse(BASE / "app" / "static" / "index.html")

    @app.get("/salud")
    def salud():
        return {"estado": "ok", "fragmentos": len(idx.chunks)}

    @app.post("/preguntar")
    def preguntar(p: Pregunta):
        try:
            return answer(p.pregunta, idx, client)
        except LLMError as e:
            raise HTTPException(status_code=503, detail=str(e))

    @app.get("/datos/resumen")
    def datos_resumen():
        if not csv_file.exists():
            raise HTTPException(status_code=404, detail="CSV no encontrado")
        return datos.resumen(csv_file)

    return app


app = create_app()

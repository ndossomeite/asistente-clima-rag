"""Flujo RAG: recuperar fragmentos -> construir prompt -> preguntar al modelo."""
from app.llm import LLMClient
from app.retrieval import BM25Index

PROMPT = """Eres un asistente. Responde SOLO con la información del contexto.
Si el contexto no contiene la respuesta, di exactamente: "No lo sé con los documentos disponibles."
Responde en español, en pocas frases.

Contexto:
{contexto}

Pregunta: {pregunta}
Respuesta:"""


def answer(question: str, index: BM25Index, llm: LLMClient, k: int = 3) -> dict:
    hits = index.search(question, k=k)
    if not hits:
        return {"respuesta": "No lo sé con los documentos disponibles.", "fuentes": []}
    contexto = "\n\n".join(f"[{c.source}]\n{c.text}" for c, _ in hits)
    text = llm.generate(PROMPT.format(contexto=contexto, pregunta=question))
    fuentes = sorted({c.source for c, _ in hits})
    return {"respuesta": text, "fuentes": fuentes}

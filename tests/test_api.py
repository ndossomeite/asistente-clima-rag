from fastapi.testclient import TestClient

from app.llm import LLMError
from app.main import create_app


class FakeLLM:
    def __init__(self):
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return "respuesta simulada"


class BrokenLLM:
    def generate(self, prompt):
        raise LLMError("caído")


def test_salud():
    c = TestClient(create_app(llm=FakeLLM()))
    assert c.get("/salud").json()["estado"] == "ok"


def test_preguntar_usa_contexto_y_devuelve_fuentes():
    llm = FakeLLM()
    c = TestClient(create_app(llm=llm))
    r = c.post("/preguntar", json={"pregunta": "¿A qué temperatura poner el aire acondicionado?"})
    assert r.status_code == 200
    assert r.json()["respuesta"] == "respuesta simulada"
    assert "ahorro_energetico.md" in r.json()["fuentes"]
    assert "24-26" in llm.prompts[0]


def test_sin_contexto_no_llama_al_modelo():
    llm = FakeLLM()
    c = TestClient(create_app(llm=llm))
    r = c.post("/preguntar", json={"pregunta": "xqzvw plmk"})
    assert r.json()["fuentes"] == [] and llm.prompts == []


def test_pregunta_invalida_422():
    c = TestClient(create_app(llm=FakeLLM()))
    assert c.post("/preguntar", json={"pregunta": "a"}).status_code == 422


def test_modelo_caido_503():
    c = TestClient(create_app(llm=BrokenLLM()))
    assert c.post("/preguntar", json={"pregunta": "energía solar paneles"}).status_code == 503


def test_resumen_datos():
    c = TestClient(create_app(llm=FakeLLM()))
    assert c.get("/datos/resumen").json()["filas_validas"] == 9


def test_pagina_de_inicio():
    r = TestClient(create_app(llm=FakeLLM())).get("/")
    assert r.status_code == 200 and "Asistente clima" in r.text

"""Lectura y validación de un CSV de mediciones (datos sintéticos de ejemplo)."""
import csv
from datetime import date
from pathlib import Path

from pydantic import BaseModel, ValidationError, field_validator


class Medicion(BaseModel):
    fecha: date
    temperatura_c: float
    consumo_kwh: float

    @field_validator("temperatura_c")
    @classmethod
    def temp_razonable(cls, v: float) -> float:
        if not -50 <= v <= 60:
            raise ValueError("temperatura fuera de rango (-50 a 60)")
        return v

    @field_validator("consumo_kwh")
    @classmethod
    def consumo_no_negativo(cls, v: float) -> float:
        if v < 0:
            raise ValueError("consumo negativo")
        return v


def cargar(path: str | Path) -> tuple[list[Medicion], list[dict]]:
    """Devuelve (filas válidas, errores con número de línea)."""
    validas: list[Medicion] = []
    errores: list[dict] = []
    with open(path, newline="", encoding="utf-8") as f:
        for n, fila in enumerate(csv.DictReader(f), start=2):
            try:
                validas.append(Medicion(**fila))
            except ValidationError as e:
                errores.append({"linea": n, "error": e.errors()[0]["msg"]})
    return validas, errores


def resumen(path: str | Path) -> dict:
    validas, errores = cargar(path)
    if not validas:
        return {"filas_validas": 0, "filas_con_error": len(errores), "errores": errores}
    temps = [m.temperatura_c for m in validas]
    cons = [m.consumo_kwh for m in validas]
    return {
        "filas_validas": len(validas),
        "filas_con_error": len(errores),
        "temperatura_media_c": round(sum(temps) / len(temps), 2),
        "temperatura_max_c": max(temps),
        "temperatura_min_c": min(temps),
        "consumo_total_kwh": round(sum(cons), 2),
        "errores": errores,
    }

"""Recuperación de texto con BM25, implementada desde cero (sin librerías de IA)."""
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


def normalize(text: str) -> list[str]:
    """Minúsculas, sin tildes, solo palabras de 2+ caracteres."""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]{2,}", text)


@dataclass(frozen=True)
class Chunk:
    source: str
    text: str


def split_into_chunks(text: str, source: str, max_chars: int = 600) -> list[Chunk]:
    """Divide por párrafos y agrupa hasta max_chars."""
    chunks: list[Chunk] = []
    current = ""
    for para in (p.strip() for p in text.split("\n\n")):
        if not para:
            continue
        if current and len(current) + len(para) + 2 > max_chars:
            chunks.append(Chunk(source, current))
            current = para
        else:
            current = f"{current}\n\n{para}" if current else para
    if current:
        chunks.append(Chunk(source, current))
    return chunks


def load_chunks(docs_dir: str | Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(Path(docs_dir).glob("*.md")):
        chunks.extend(split_into_chunks(path.read_text(encoding="utf-8"), path.name))
    return chunks


class BM25Index:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1, self.b = k1, b
        self.tokens = [normalize(c.text) for c in chunks]
        self.tf = [Counter(t) for t in self.tokens]
        self.avg_len = (sum(len(t) for t in self.tokens) / len(self.tokens)) if self.tokens else 0.0
        df: Counter = Counter()
        for t in self.tf:
            df.update(t.keys())
        n = len(chunks)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        q = normalize(query)
        scored = []
        for i, tf in enumerate(self.tf):
            length = len(self.tokens[i])
            score = 0.0
            for w in q:
                if w not in tf:
                    continue
                f = tf[w]
                denom = f + self.k1 * (1 - self.b + self.b * length / self.avg_len)
                score += self.idf[w] * f * (self.k1 + 1) / denom
            if score > 0:
                scored.append((self.chunks[i], score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:k]

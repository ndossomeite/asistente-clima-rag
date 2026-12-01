from app.retrieval import BM25Index, Chunk, load_chunks, normalize, split_into_chunks


def test_normalize_quita_tildes_y_minusculas():
    assert normalize("Energía SOLAR, año!") == ["energia", "solar", "ano"]


def test_split_agrupa_parrafos_y_respeta_limite():
    texto = "a" * 300 + "\n\n" + "b" * 300 + "\n\n" + "c" * 100
    chunks = split_into_chunks(texto, "x.md", max_chars=650)
    assert len(chunks) == 2
    assert all(c.source == "x.md" for c in chunks)


def test_busqueda_devuelve_el_chunk_relevante():
    chunks = [Chunk("a", "paneles solares y electricidad"), Chunk("b", "ola de calor y agua")]
    res = BM25Index(chunks).search("paneles solares", k=1)
    assert res[0][0].source == "a"


def test_busqueda_sin_coincidencias_devuelve_vacio():
    idx = BM25Index([Chunk("a", "paneles solares")])
    assert idx.search("zzzzz") == []


def test_indice_vacio_no_falla():
    assert BM25Index([]).search("hola") == []


def test_documentos_reales_se_cargan():
    assert len(load_chunks("docs")) >= 4

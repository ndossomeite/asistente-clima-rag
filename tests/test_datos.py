from app.datos import cargar, resumen


def test_detecta_filas_invalidas(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text(
        "fecha,temperatura_c,consumo_kwh\n2026-01-01,20,10\n2026-01-02,999,10\n2026-01-03,20,-1\nmala,20,10\n"
    )
    ok, errores = cargar(f)
    assert len(ok) == 1
    assert [e["linea"] for e in errores] == [3, 4, 5]


def test_resumen_calcula_estadisticas(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("fecha,temperatura_c,consumo_kwh\n2026-01-01,10,100\n2026-01-02,20,50\n")
    r = resumen(f)
    assert r["temperatura_media_c"] == 15.0
    assert r["consumo_total_kwh"] == 150.0


def test_csv_de_ejemplo():
    r = resumen("data/ejemplo_sintetico.csv")
    assert r["filas_validas"] == 9 and r["filas_con_error"] == 3

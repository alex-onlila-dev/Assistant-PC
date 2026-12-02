import jarvis.tools  # noqa: F401  (enregistre les outils)
from jarvis.tools.files import search_content


def test_finds_lines_case_insensitively(tmp_path, config):
    note = tmp_path / "notes.txt"
    note.write_text("Rien ici\nUne Facture à payer\nfacture encore\n", encoding="utf-8")

    result = search_content("facture", root=str(tmp_path))

    assert result["nombre"] == 1
    entry = result["resultats"][0]
    assert entry["fichier"] == str(note.resolve())
    assert entry["occurrences"] == 2
    assert [e["ligne"] for e in entry["extraits"]] == [2, 3]
    assert "Facture" in entry["extraits"][0]["extrait"]


def test_searches_cp1252_file(tmp_path, config):
    note = tmp_path / "note.txt"
    note.write_bytes("café crème".encode("cp1252"))

    result = search_content("café", root=str(tmp_path))

    assert result["nombre"] == 1
    assert "café" in result["resultats"][0]["extraits"][0]["extrait"]


def test_case_sensitive_search(tmp_path, config):
    note = tmp_path / "notes.txt"
    note.write_text("Facture\nfacture\n", encoding="utf-8")

    assert search_content("Facture", root=str(tmp_path), case_sensitive=True)["resultats"][0]["occurrences"] == 1
    assert search_content("facture", root=str(tmp_path), case_sensitive=True)["resultats"][0]["occurrences"] == 1


def test_filters_extensions(tmp_path, config):
    (tmp_path / "notes.txt").write_text("facture", encoding="utf-8")
    (tmp_path / "code.py").write_text("# facture", encoding="utf-8")

    result = search_content("facture", root=str(tmp_path), extensions=["py"])

    assert result["nombre"] == 1
    assert result["resultats"][0]["fichier"].endswith("code.py")


def test_skips_binary_and_large_files(tmp_path, config):
    config["search"]["content_max_file_mb"] = 0.001
    (tmp_path / "texte.txt").write_text("facture", encoding="utf-8")
    (tmp_path / "binaire.bin").write_bytes(b"\x00facture")
    (tmp_path / "gros.txt").write_text("facture\n" + "x" * 2000, encoding="utf-8")

    result = search_content("facture", root=str(tmp_path))

    assert result["nombre"] == 1
    assert result["resultats"][0]["fichier"].endswith("texte.txt")


def test_stops_at_max_results(tmp_path, config):
    config["search"]["content_max_results"] = 2
    for i in range(3):
        (tmp_path / f"note{i}.txt").write_text("facture", encoding="utf-8")

    result = search_content("facture", root=str(tmp_path))

    assert result["nombre"] == 2
    assert result["limite_atteinte"] is True


def test_empty_query_is_rejected(tmp_path, config):
    try:
        search_content("   ", root=str(tmp_path))
    except ValueError as e:
        assert "vide" in str(e)
    else:
        raise AssertionError("une recherche vide doit être refusée")

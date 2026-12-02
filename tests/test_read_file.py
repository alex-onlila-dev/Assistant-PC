from pathlib import Path

import jarvis.tools  # noqa: F401  (enregistre les outils)
from jarvis.tools.files import read_file


def test_large_file_is_not_loaded_entirely(tmp_path, config, monkeypatch):
    max_chars = config["analysis"]["max_chars"]
    big = tmp_path / "grand.txt"
    big.write_text("a" * (max_chars * 3), encoding="utf-8")

    def forbidden(*args, **kwargs):
        raise AssertionError("le fichier ne doit pas être lu en entier")

    monkeypatch.setattr(Path, "read_text", forbidden)

    result = read_file(str(big))

    assert result["contenu"].endswith("[tronqué]")
    assert result["contenu"].startswith("a" * max_chars)


def test_cp1252_file_is_decoded(tmp_path, config):
    note = tmp_path / "note.txt"
    note.write_bytes("café crème".encode("cp1252"))

    assert read_file(str(note))["contenu"] == "café crème"

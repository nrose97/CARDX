from pathlib import Path

import pytest

from app.import_engine import ImportEngine, ImportEngineError


def test_import_preserves_nested_files_and_verifies_hashes(tmp_path):
    media = tmp_path / "media"
    card = media / "card-uuid"
    (card / "DCIM" / "100MEDIA").mkdir(parents=True)
    (card / "DCIM" / "100MEDIA" / "IMG_0001.JPG").write_bytes(b"photo-bytes")
    storage = tmp_path / "external-ssd"

    result = ImportEngine(media, storage).import_card("card-uuid")

    copied = Path(result["destination"]) / "DCIM" / "100MEDIA" / "IMG_0001.JPG"
    assert copied.read_bytes() == b"photo-bytes"
    assert result["file_count"] == 1
    assert result["manifest"][0]["path"] == "DCIM/100MEDIA/IMG_0001.JPG"
    assert len(result["manifest"][0]["sha256"]) == 64


@pytest.mark.parametrize("device_id", ["", ".", "..", "../etc", "/etc", "a/b", r"a\\b"])
def test_rejects_unsafe_device_identifiers(tmp_path, device_id):
    media = tmp_path / "media"
    media.mkdir()
    with pytest.raises(ImportEngineError):
        ImportEngine(media, tmp_path / "storage").import_card(device_id)


def test_rejects_symlinked_card_directory(tmp_path):
    media = tmp_path / "media"
    media.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (media / "card-link").symlink_to(outside, target_is_directory=True)

    with pytest.raises(ImportEngineError):
        ImportEngine(media, tmp_path / "storage").import_card("card-link")


def test_rejects_symlinked_file_inside_card(tmp_path):
    media = tmp_path / "media"
    card = media / "card"
    card.mkdir(parents=True)
    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("must not be copied", encoding="utf-8")
    (card / "linked.txt").symlink_to(outside_file)

    with pytest.raises(ImportEngineError):
        ImportEngine(media, tmp_path / "storage").import_card("card")


def test_source_card_is_never_modified(tmp_path):
    media = tmp_path / "media"
    card = media / "card"
    card.mkdir(parents=True)
    source = card / "photo.raw"
    source.write_bytes(b"original")

    ImportEngine(media, tmp_path / "storage").import_card("card")

    assert source.read_bytes() == b"original"

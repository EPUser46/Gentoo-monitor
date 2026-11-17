import pytest
import history
from monitor import collect_snapshot


def test_collect_snapshot(tmp_path, monkeypatch):
    monkeypatch.setattr(
        history,
        "DATABASE_PATH",
        tmp_path / "test_history.db",
    )

    #monitor functions reference history.py module
    folder = tmp_path / "monitored"
    folder.mkdir()

    (folder / "example.txt").write_text("hello")

    snapshot_id = collect_snapshot(folder)

    snapshots = history.get_directory_snapshots(
        str(folder.resolve())
    )

    assert len(snapshots) == 1
    assert snapshots[0][0] == snapshot_id

    entries = history.get_directory_entries(snapshot_id)

    assert entries[str(folder / "example.txt")] == 5

    assert len(history.get_snapshots()) == 1


def test_collect_snapshot_invalid_directory(tmp_path):
    missing = tmp_path / "missing"

    with pytest.raises(ValueError):
        collect_snapshot(missing)
import history

def test_save_and_retrieve_snapshot(tmp_path, monkeypatch):
    test_database = tmp_path / "test_history.db"

    monkeypatch.setattr(
        history,
        "DATABASE_PATH",
        test_database
    )

    history.initialize_database()

    assert history.get_snapshots() == []

    history.save_snapshot(
        used = 500,
        total = 1000,
        free = 500
    )

    snapshots = history.get_snapshots()

    assert len(snapshots) == 1

    timestamp, used, total, free = snapshots[0]

    assert timestamp
    assert used == 500
    assert total == 1000
    assert free == 500

def test_snapshot_persists(tmp_path, monkeypatch):
    monkeypatch.setattr(
        history,
        "DATABASE_PATH",
        tmp_path / "history.db"
    )

    history.initialize_database()
    history.save_snapshot(100, 1000, 900)

    # get_snapshots() opens a separate database connection
    # thus, checks that inserted snapshot can be read independently
    snapshots = history.get_snapshots()

    assert len(snapshots) == 1
    assert snapshots[0][1:] == (100, 1000, 900)


def test_directory_snapshot_storage(tmp_path, monkeypatch):
    test_database = tmp_path / "test_history.db"

    monkeypatch.setattr(
        history,
        "DATABASE_PATH",
        test_database
    )

    history.initialize_database()

    entries = [
        {
            "path": "/home/user/Projects",
            "size": 100
        },
        {
            "path": "/home/user/Downloads",
            "size": 50
        }
    ]

    snapshot_id = history.save_directory_snapshot(
        "/home/user",
        entries
    )

    snapshots = history.get_directory_snapshots(
        "/home/user"
    )

    assert len(snapshots) == 1
    assert snapshots[0][0] == snapshot_id

    stored_entries = history.get_directory_entries(
        snapshot_id
    )

    assert stored_entries == {
        "/home/user/Projects": 100,
        "/home/user/Downloads": 50
    }

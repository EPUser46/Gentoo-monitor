from scanner import bytes_to_gib, percentage_used, get_directory_size, list_directory, walk_files

import os

# Unit tests:

def test_bytes_to_gib():
    assert bytes_to_gib(0) == 0
    assert bytes_to_gib(1024 ** 3) == 1.0
    assert bytes_to_gib(2 * 1024 ** 3) == 2.0

def test_percentage_used():
    assert percentage_used(50, 100) == 50.0
    assert percentage_used(25, 100) == 25.0
    assert percentage_used(0, 100) == 0.0
    assert percentage_used(0, 0) == 0.0

def test_empty_directory(tmp_path):
    # pytest "tmp_path" creates an empty temp dir for testing
    size, errors = get_directory_size(tmp_path)

    assert size == 0
    assert errors == []

def test_nonempty_directry(tmp_path):
    (tmp_path / "file1.txt").write_bytes(b"cat")
    (tmp_path / "file2.txt").write_bytes(b"hello")

    size, errors = get_directory_size(tmp_path)

    assert size == 8
    assert errors == []

def test_nested_directories(tmp_path):
    folder = tmp_path / "Projects"
    folder.mkdir()

    subfolder = folder / "Python"
    subfolder.mkdir()

    (folder / "README.md").write_bytes(b"hello")
    (subfolder / "main.py").write_bytes(b"1234567890")

    size, errors = get_directory_size(folder)

    assert size == 15
    assert errors == []

def test_symlinks(tmp_path):
    original = tmp_path / "original.txt"
    original.write_bytes(b"test")
    link = tmp_path / "shortcut.txt"
    link.symlink_to(original)
    size, errors = get_directory_size(tmp_path)

    assert size == 4
    assert errors == []

def test_list_directory(tmp_path):
    (tmp_path / "notes.txt").write_bytes(b"hello")
    folder = tmp_path / "Projects"
    folder.mkdir()
    (folder / "main.py").write_bytes(b"123456789")

    entries, errors = list_directory(tmp_path)

    assert errors == []
    assert len(entries) == 2
    # create a dictionary b/c list_directory sorts by size, so we can't assume order of files
    by_name = {entry["name"]: entry 
               for entry in entries
            }
    assert by_name["notes.txt"]["type"] == "File"
    assert by_name["notes.txt"]["size"] == 5
    assert by_name["Projects"]["type"] == "Folder"
    assert by_name["Projects"]["size"] == 9

def test_list_directory_sorted_by_size(tmp_path):
    (tmp_path / "small.txt").write_bytes(b"a")
    (tmp_path / "large.txt").write_bytes(b"abcdefghij")

    entries, errors = list_directory(tmp_path)

    assert errors == []
    assert [entry["name"] for entry in entries] == [
        "large.txt",
        "small.txt",
    ]

# Using monkeypatch (pytest feature), which temporarily replaces functions/values during a test
# create fake scandir os function that raises permission denied error
def test_scan_permission_error(tmp_path, monkeypatch):
    original_scandir = os.scandir

    def fake_scandir(path):
        if os.fspath(path) == os.fspath(tmp_path):
            raise PermissionError("Permission denied")
        
        return original_scandir(path)

    monkeypatch.setattr(os, "scandir", fake_scandir)
    size, errors = get_directory_size(tmp_path)
    assert size == 0
    assert len(errors) == 1
    assert "Permission denied" in errors[0]

def test_walk_files(tmp_path):
    folder = tmp_path / "nested"
    folder.mkdir()

    (tmp_path / "first.txt").write_bytes(b"meow")
    (folder / "second.txt").write_bytes(b"hello")

    errors = []
    files = list(walk_files(tmp_path, errors))

    assert errors == []
    assert len(files) == 2

    by_name = {file["name"]: file for file in files}

    assert by_name["first.txt"]["size"] == 4
    assert by_name["second.txt"]["size"] == 5

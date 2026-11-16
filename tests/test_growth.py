from growth import compare_snapshots

def test_compare_snapshots():
    old = {
        "Projects": 100,
        "Downloads": 50
    }

    new = {
        "Projects": 150,
        "Pictures": 30
    }

    changes = compare_snapshots(old, new)

    by_path = {
        item["path"]: item
        for item in changes
    }

    assert by_path["Projects"]["change"] == 50
    assert by_path["Pictures"]["change"] == 30
    assert by_path["Downloads"]["change"] == -50

def test_no_growth():
    old = {"Projects": 100}
    new = {"Projects": 100}

    changes = compare_snapshots(old, new)

    assert changes[0]["change"] == 0
# Growth: compare snapshots (old vs new), analyze data

def compare_snapshots(old_entries: dict[str, int], new_entries: dict[str, int]):
    changes = []

    # Union of two dictionary keys
    # in old_entries and new_entries, some can change, some can disappear/appear
    all_paths = old_entries.keys() | new_entries.keys()

    for path in all_paths:
        # retrieve size, or 0 if not present
        old_size = old_entries.get(path, 0)
        new_size = new_entries.get(path, 0)

        changes.append({
            "path": path,
            "old_size": old_size,
            "new_size": new_size,
            "change": new_size - old_size
        })

    changes.sort(key=lambda item: item["change"], reverse=True)

    return changes

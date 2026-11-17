# Monitor: Collects snapshots of disk usage

import argparse
from pathlib import Path
from scanner import get_disk_usage, list_directory
from history import (
    initialize_database,
    save_snapshot,
    save_directory_snapshot
)

# collect_snapshot takes in a path, saves a snapshot, and returns id of snapshot
def collect_snapshot(root_path: Path) -> int:
    # expands into home dir, converts path into absolute, normalized path -> consistency
    root_path = root_path.expanduser().resolve()

    if not root_path.is_dir():
        raise ValueError(f"Not a directory: {root_path}")

    # Collect disk usage for the filesystem containing root_path
    disk = get_disk_usage(str(root_path))
    # Collect the sizes of the directory's immediate children.
    entries, errors = list_directory(root_path)

    if errors:
        for error in errors:
            print(f"Scan error: {error}")
        raise RuntimeError(f"Directory scan incomplete: {len(errors)} errors")

    # save only after successful collection of snapshot
    initialize_database()

    save_snapshot(
        used=disk["used"],
        total=disk["total"],
        free=disk["free"],
    )

    snapshot_id = save_directory_snapshot(
        str(root_path),
        entries,
    )

    print(f"Saved directory snapshot #{snapshot_id}")
    print(f"Monitored directory: {root_path}")
    print(f"Recorded {len(entries)} entries")

    return snapshot_id


def main():
    parser = argparse.ArgumentParser(
        description="Collect a Gentoo Disk Monitor Snapshot"
    )

    parser.add_argument(
        "--path",
        type=Path,
        default=Path.home(),
        help="Directory to monitor (default: home dir)",
    )

    args = parser.parse_args()
    collect_snapshot(args.path)

# only run main when we execute this script
if __name__ == "__main__":
    main()
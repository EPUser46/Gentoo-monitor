# scanner: Retrieve system information from laptop

# python's stdlib shell utilities module
import shutil

# python's module for interating with my os
import os
# python's module for representing/manipulating filesystem paths
from pathlib import Path

# get_disk_usage takes in a filesystem path (default is Linux root fs)
# and retrieves 3 measurements (total, used, free) of disk usage (byte-count) from 
# the fs containing that path from the os
def get_disk_usage(path="/"):
    usage = shutil.disk_usage(path)

    return {
        "total": usage.total,
        "used": usage.used,
        "free": usage.free
    }

# bytes_to_gib converts byte value to GiB (Same as Linux's 'df -h')
# 1 GiB = 1024^3 bytes
def bytes_to_gib(bytes_count):
    return bytes_count / (1024 ** 3)

# percentage_used takes in 2 numbers (used, total) and calculates the
# percentage used
def percentage_used(used, total):
    if total == 0:
        return 0.0
    return (used / total) * 100


# get_directory_size takes an input fs path, and returns the total size of its directory
# modified: return total size AND list of errors found
def get_directory_size(path: Path) -> tuple[int, list[str]]:
    total_size = 0
    # keep track of when we can't read a dir
    errors = []
    # outer try: catch error when iterating/opening directory
    try:
        with os.scandir(path) as entries:
            for entry in entries:
                # inner try: catch error when reading individual entry/file
                try:
                    # symlink is a special type of file that is a pointer to another file/dir
                    # don't include size of symlinks
                    if entry.is_symlink():
                        continue
                    # if entry is a file (don't follow symlinks), directly add size
                    # need "follow_symlinks=False" twice for 2 different operations:
                    # check type of entry; retrieve metadata about entry
                    if entry.is_file(follow_symlinks=False):
                        file_info = entry.stat(follow_symlinks=False)
                        file_size = file_info.st_size
                        total_size += file_size
                    # if entry is a directory, recurse on that entry
                    elif entry.is_dir(follow_symlinks=False):
                        size, sub_errors = get_directory_size(
                            Path(entry.path)
                        )
                        total_size += size
                        # extend adds all errors of one list to another list
                        errors.extend(sub_errors)

                except OSError as error:
                    errors.append(f"{entry.path}: {error}")
    # if unable to scan path for some reason (e.g. permission denied)
    # limitation: reported size may be inaccurate if we are skipping some files
    except OSError as error:
        errors.append(f"{path}: {error}")

    return total_size, errors

#list_directory shows individual files in directory
# return a dictionary with 4 pieces of data for each entry: [name, path, type, size] AND list of errors
# recursively calculates size of subdirs
def list_directory(path: Path) -> tuple[list[dict], list[str]]:
    results = []
    errors = []

    try:
        with os.scandir(path) as entries:
            for entry in entries:
                try:
                    if entry.is_symlink():
                        continue
                    if entry.is_file(follow_symlinks=False):
                        size = entry.stat(follow_symlinks=False).st_size
                        kind = "File"
                    elif entry.is_dir(follow_symlinks=False):
                        size, sub_errors = get_directory_size(Path(entry.path))
                        errors.extend(sub_errors)
                        kind = "Folder"
                    else:
                        continue

                    results.append({
                        "name": entry.name,
                        "path": entry.path,
                        "type": kind,
                        "size": size
                    })
                except OSError as error:
                    errors.append(f"{entry.path}: {error}")

    except OSError as error:
        errors.append(f"{entry.path}: {error}")
    

    results.sort(key=lambda item: item["size"], reverse=True)
    return results, errors


# testing scanner
if __name__ == "__main__":
    disk = get_disk_usage("/")

    total = bytes_to_gib(disk["total"])
    used = bytes_to_gib(disk["used"])
    free = bytes_to_gib(disk["free"])
    percentage = percentage_used(used, total)

    print(f"Total: {total:1f} GiB")
    print(f"Used: {used:.1f} GiB")
    print(f"Available: {free:.1f} GiB")
    print(f"Usage: {percentage:.1f}%")

    print("\nHome directory usage:")

    home = Path.home()

    for name, size in scan_directory(home):
        print(f"{name:30} {bytes_to_gib(size):8.2f} GiB")
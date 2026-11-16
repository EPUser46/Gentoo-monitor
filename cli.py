# CLI: command-line interface for gentoo disk monitor

# Commands:
# - scan
# - largest
# - benchmark

# use Python's argparse library (parse & interpret cl args) and pathlib module:
import argparse
# for benchmarking
import statistics, time
from pathlib import Path
from scanner import list_directory, bytes_to_gib, find_largest_files, get_directory_size


def error_handling(errors):
    if errors:
        print(f"\nWarning: {len(errors)} scanning error(s).")
        for error in errors:
            print(f" {error}")

# run scan from cli
def run_scan(path: Path):
    entries, errors = list_directory(path)

    print(f"\nDirectory: {path.resolve()}\n")

    for entry in entries:
        size_gib = bytes_to_gib(entry["size"])

        print(f"{entry['type']:<8} "
              f"{size_gib:>10.2f} GiB "
              f"{entry['name']}"
              )

    error_handling(errors)

# run largest from cli
def run_largest(path: Path, limit: int):
    files, errors = find_largest_files(path, limit)

    print(f"\nLargest {limit} files in {path.resolve()}\n")

    for file in files:
        size_gib = bytes_to_gib(file["size"])
        print(f"{size_gib:>10.2f} GiB {file['path']}")

    error_handling(errors)

# measure multiple runs for benchmarking (runs may be different speeds)
def run_benchmark(path: Path, runs: int):
    durations = []

    print(f"\nBenchmarking: {path.resolve()}")
    print(f"Runs: {runs}\n")

    for i in range(runs):
        start = time.perf_counter()
        size, errors = get_directory_size(path)
        elapsed = time.perf_counter() - start
        durations.append(elapsed)

        print(
            f"Run {i+1}: {elapsed:.4f} seconds "
            f"({bytes_to_gib(size):.2f} GiB)"
        )

        error_handling(errors)

    print("\nResults:")
    print(f"  Average: {statistics.mean(durations):.4f} seconds")
    print(f"  Median: {statistics.median(durations):.4f} seconds")
    print(f"  Fastest: {min(durations):.4f} seconds")
    print(f"  Slowest: {max(durations):.4f} seconds")

def main():
    parser = argparse.ArgumentParser(description="Analyze my gentoo laptop disk usage")

    # "dest='command'" tells argparse to store the selected command in "args.command"
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser("scan", help="Display directory contents & sizes.")
    scan_parser.add_argument("path", type=Path)

    largest_parser = subparsers.add_parser("largest", help="Find the largest files")
    largest_parser.add_argument("path", type=Path)
    # optional argument
    largest_parser.add_argument("--limit", type=int, default=10)

    benchmark_parser = subparsers.add_parser("benchmark", help="Measure directory scan performance")
    benchmark_parser.add_argument("path", type=Path)
    # optional argument
    benchmark_parser.add_argument("--runs", type=int, default=3)


    # adds positional argument "path", converts to Path object
    # parser.add_argument("path", type=Path, help="Directory to scan")

    args = parser.parse_args()

    # Precondition check of args
    if args.command == "largest" and args.limit < 1:
        parser.error("--limit must be at least 1")
    if args.command == "benchmark" and args.runs < 1:
        parser.error("--runs must be at least 1")

    if args.command == "scan":
        run_scan(args.path)
    elif args.command == "largest":
        run_largest(args.path, args.limit)
    elif args.command == "benchmark":
        run_benchmark(args.path, args.runs)

if __name__ == "__main__":
    main()
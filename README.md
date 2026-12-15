# Gentoo Disk Monitor

A Python-based filesystem monitoring and disk usage
visualization tool developed for my Gentoo Linux system.

I started this project to better understand filesystem
behavior, storage consumption, and the performance of
recursive directory traversal.

The purpose of this project is for me to achieve a greater understanding of my own computer. It is exploratory and born out of my own amusement.

## Installation

```bash
git clone https://github.com/EPUser46/Gentoo-monitor.git
cd Gentoo-monitor

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Dashboard

```bash
streamlit run app.py
```

### Command-Line Interface

Scan a directory:

```bash
python cli.py scan ~/Documents
```

Find the 10 largest files:

```bash
python cli.py largest ~/Documents --limit 10
```

Benchmark directory traversal:

```bash
python cli.py benchmark ~/Documents --runs 5
```

## Project Structure

| File | Purpose |
|---|---|
| `scanner.py` | Filesystem traversal and size calculations |
| `app.py` | Interactive Streamlit dashboard |
| `cli.py` | Command-line interface and benchmarking |
| `history.py` | SQLite snapshot storage |
| `growth.py` | Comparison of historical snapshots |
| `monitor.py` | Automated disk usage monitoring |
| `tests/` | Automated tests |

## Testing

```bash
python -m pytest
```

## More info:
## Components:

### Scanner
Retrieves information from my OS

Python modules used: shutil, os, and pathlib 

**Disk usage:**
Scanner is able to get disk usage from a given filesystem path.

**Directory sizes:**
Scanner is able to get a list of directory sizes given a filesystem directory.
Added caching and recursion for efficiency.

Also is able to find n largest files from a given directory.

Refactored directory traversal to be more efficient.


*Areas of Interest*:
* When getting dir sizes, no way for os module to access sizes of dir's that it doesn't have permission to -> dir size readings may be an underestimate
* Counts logical file sizes (may differ from disk space reported by du)
* may follow into mounted filesystems (don't recursively scan / yet)


### App
Dashboard data visualizer

Python modules used: streamlit, pandas, pathlib, plotly express

Creates:
* Columns to display disk usage
* Progress bar to display
* At start, auto scans home directory
* Buttons to scan ("Open") into subdirectories
* Bar-chart for directory sizes
* Button to save a snapshot of disk usage
* Line-chart to view disk usage over time
* Treemap of home directory


### History
Python modules used: SQLite


Saves snapshots of disk usage


### CLI
Python modules used: argparse, statistics, time

Cli has the following commands:
* scan -> lists all files in the given path, with sizes
* largest --limit -> lists limit number of the largest files in the given path
* benchmark --runs -> performs runs number of benchmarking tests on the given path


### Growth
Compares two data snapshots.


### Monitor
Adds support for automated scheduled daily disk usage screenshot collection using cron on my OpenRC-based Gentoo system.


### Testing
Automated tests set up for scanner, history (using pytest monkeypatch), growth, and monitor

Github Actions CI Workflow status:

![Python Tests](https://github.com/EPUser46/Gentoo-monitor/actions/workflows/tests.yml/badge.svg)

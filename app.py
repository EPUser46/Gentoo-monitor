# App: display measurements in browser

# using Streamlit to build dashboard
import streamlit as st

from pathlib import Path
# pandas is python library for data manipulation/analysis/cleaning
import pandas as pd

# Using plotly express, a python data visualization library, to build a treemap
import plotly.express as px

# connect data reading to dashboard
from scanner import get_disk_usage, bytes_to_gib, percentage_used, list_directory

# connect history to dashboard
from history import (initialize_database, save_snapshot, get_snapshots, 
                     save_directory_snapshot, get_directory_entries, get_directory_snapshots
                )
from growth import compare_snapshots

# Set page title
st.set_page_config(page_title="Gentoo System Monitor", layout="wide")
st.title("Gentoo System Monitor!")



## Disk Usage ##

disk = get_disk_usage("/")

total = bytes_to_gib(disk["total"])
used = bytes_to_gib(disk["used"])
free = bytes_to_gib(disk["free"])
percentage = percentage_used(used, total)

# create 3 columns in dashboard
col1, col2, col3 = st.columns(3)

# display large number w/ label
col1.metric("Total Storage", f"{total:.1f} GiB")
col2.metric("Used Storage", f"{used:.1f} GiB")
col3.metric("Available Storage", f"{free:.1f} GiB")

# creates progress bar
st.progress(min(percentage / 100, 1.0))
st.write(f"Disk usage: {percentage:.1f}%")



## Directory Usage ##

# Initial: set start from my home directory
if "current_path" not in st.session_state:
    st.session_state.current_path = Path.home()

st.subheader("Directory Usage")

current_path = st.session_state.current_path

st.write(f"Current directory: {current_path} ")

# sets up caching!
# '@st.cache_data' allows function to remember results
# -> this needs to identify func args to determine whether it has already cached a result
# 'ttl' -> "time to live", cache results expire after 60sec
# cached_list_directory takes in a path, returns Path object (pathlib.Path objects are hashable)
# Note: can be common to convert objects to strings and back for this case for easy hash usage,
# but not needed here.
@st.cache_data(ttl=60)
def cached_list_directory(path: Path) -> tuple[list[dict], list[str]]:
    return list_directory(path)

# navigate to parent directory
if current_path != Path.home():
    if st.button("Back"):
        st.session_state.current_path = current_path.parent
        st.rerun()

# scan current directory
with st.spinner("Scanning directory..."):
    entries, errors = cached_list_directory(current_path)

if errors:
    st.warning(f"Scan incomplete: {len(errors)} error(s) encountered.")

    with st.expander("View scanning errors"):
        for error in errors:
            st.write(f"- {error}")
else:
    st.success("Directory scanned successfully; No errors found!")

# display all dir sizes
data = [
    {
        "Name": entry["name"],
        "Type": entry["type"],
        "Size (GiB)": bytes_to_gib(entry["size"])
    } for entry in entries
]

df_directories = pd.DataFrame(data)

if not df_directories.empty:
    st.bar_chart(df_directories, x="Name", y="Size (GiB)")
else:
    st.info("Directory was empty/couldn't be scanned.")

#display interactive folder buttons!
st.subheader("Contents")

for entry in entries:
    col1, col2, col3 = st.columns([5, 2, 1])

    col1.write(entry["name"])
    col2.write(f'{bytes_to_gib(entry["size"]):.2f} GiB')

    if entry["type"] == "Folder":
        if col3.button("Open", key=entry["path"]):
            st.session_state.current_path = Path(entry["path"])
            st.rerun()

# Refresh Button:
# cached results can become outdated.
if st.button("Refresh Directory"):
    cached_list_directory.clear()
    st.rerun()


## Disk History ##


#Set up disk history with dashboard

st.subheader("Disk Usage History:")

initialize_database()

# use button: Streamlit reruns app when user interacts w/ a widget
# make snapshot saving explicit
if st.button("Save current Snapshot"):
    save_snapshot(disk["used"], disk["total"], disk["free"])
    st.success("Saved Snapshot!")

# if there are snapshots, set up line chart
snapshots = get_snapshots()
if snapshots:
    df_history = pd.DataFrame(
        snapshots,
        columns=["Timestamp", "Used", "Total", "Free"]
    )

    df_history["Timestamp"] = pd.to_datetime(df_history["Timestamp"], utc=True)
    df_history["Used (GiB)"] = df_history["Used"].apply(bytes_to_gib)

    st.line_chart(
        df_history,
        x="Timestamp",
        y="Used (GiB)"
    )
else:
    st.info("No snapshots saved yet.")



## Disk Usage Treemap ##

entries, errors = cached_list_directory(current_path)
st.subheader("Disk Usage Treemap")

if entries:
    df_treemap = pd.DataFrame([
        {
            "Name": entry["name"],
            "Size": entry["size"]
        }
        for entry in entries
    ])

    fig = px.treemap(
        df_treemap,
        path=["Name"],
        values="Size",
        title=f"Storage Usage: {current_path}"
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No files/folder to display.")



##  Directory Growth Comparison  ##

st.subheader("Directory Growth Tracking")

root_path = str(current_path.resolve())

if st.button("Save Directory Snapshot"):
    entries, errors = list_directory(current_path)

    # Don't save when errors exist
    if errors: 
        st.error(
            f"Scan incomplete: {len(errors)} errors. "
            "Snapshot couldn't be saved."
        )
    else:
        snapshot_id = save_directory_snapshot(
            root_path,
            entries
        )
        st.success(f"Saved snapshot #{snapshot_id}")

snapshots = get_directory_snapshots(root_path)

if len(snapshots) >= 2:
    new_id, new_timestamp = snapshots[0]
    old_id, old_timestamp = snapshots[1]

    old_entries = get_directory_entries(old_id)
    new_entries = get_directory_entries(new_id)

    changes = compare_snapshots(
        old_entries,
        new_entries
    )

    df_growth = pd.DataFrame(changes)

    df_growth["Previous (GiB)"] = (
        df_growth["old_size"] / (1024 ** 3)
    )

    df_growth["Current (GiB)"] = (
            df_growth["new_size"] / (1024 ** 3)
        )

    df_growth["Change (GiB)"] = (
            df_growth["change"] / (1024 ** 3)
        )

    st.write(f"Comparing {old_timestamp} to {new_timestamp}")

    st.dataframe(
        df_growth[
            [
                "path",
                "Previous (GiB)",
                "Current (GiB)",
                "Change (GiB)"
            ]
        ],
        hide_index=True
    )

    st.bar_chart(
        df_growth,
        x="path",
        y="Change (GiB)"
    )

else:
    st.info("Save at least two snapshots to compare growth.")
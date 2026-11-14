# app: display measurements in browser

# using Streamlit to build dashboard
import streamlit as st

from pathlib import Path
# pandas is python library for data manipulation/analysis/cleaning
import pandas as pd

# connect data reading to dashboard
from scanner import get_disk_usage, bytes_to_gib, percentage_used, list_directory

# connect history to dashboard
from history import initialize_database, save_snapshot, get_snapshots

# Set page title
st.set_page_config(page_title="Gentoo System Monitor", layout="wide")
st.title("Gentoo System Monitor!")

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

# Initial: set start from my home directory
if "current_path" not in st.session_state:
    st.session_state.current_path = Path.home()

st.subheader("Directory Usage")

current_path = st.session_state.current_path

st.write(f"Current directory: {current_path} ")

# navigate to parent directory
if current_path != Path.home():
    if st.button("Back"):
        st.session_state.current_path = current_path.parent
        st.rerun()

# scan current directory
with st.spinner("Scanning directory..."):
    entries = list_directory(current_path)

# display all dir sizes
data = [
    {
        "Name": entry["name"],
        "Type": entry["type"],
        "Size (GiB)": bytes_to_gib(entry["size"])
    } for entry in entries
]

df = pd.DataFrame(data)

if not df.empty:
    st.bar_chart(df, x="Name", y="Size (GiB)")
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


# set up disk history with dashboard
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
    df = pd.DataFrame(
        snapshots,
        columns=["Timestamp", "Used", "Total", "Free"]
    )

    df["Timestamp"] = pd.to_datetime(df["Timestamp"], utc=True)
    df["Used (GiB)"] = df["Used"].apply(bytes_to_gib)

    st.line_chart(
        df,
        x="Timestamp",
        y="Used (GiB)"
    )
else:
    st.info("No snapshots saved yet.")
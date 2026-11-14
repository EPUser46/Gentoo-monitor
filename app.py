# app: display measurements in browser

# using Streamlit
import streamlit as st

from scanner import get_disk_usage, bytes_to_gib, percentage_used

st.set_page_config(page_title="Gentoo System Monitor", layout="wide")
st.title("Gentoo System Monitor!")

disk = get_disk_usage("/")

total = bytes_to_gib(disk["total"])
used = bytes_to_gib(disk["used"])
free = bytes_to_gib(disk["free"])
percentage = percentage_used(used, total)

col1, col2, col3 = st.columns(3)

col1.metric("Total Storage", f"{total:.1f} GiB")
col2.metric("Used Storage", f"{used:.1f} GiB")
col3.metric("Available Storage", f"{free:.1f} GiB")

st.progress(min(percentage / 100, 1.0))
st.write(f"Disk usage: {percentage:.1f}%")
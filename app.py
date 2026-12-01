import streamlit as st
import pandas as pd

# Page setup
st.set_page_config(page_title="Campus Grievance Root-Cause AI", layout="wide")
st.title("🎓 Campus Grievance Root-Cause & Prevention System")
st.write(
    "Ye system baar-baar aane wali college complaints ka pattern pakad kar unka asli kaaran (Root Cause) batata hai.")

# Data load karna
df = pd.read_csv("complaints.csv")

# Top metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total Complaints", len(df))
col2.metric("Affected Locations", df["location"].nunique())
col3.metric("Categories", df["category"].nunique())

st.divider()

# Repeat-Complaint Detection Logic (Location + Category ke base par)
st.subheader("🚨 Repeat Complaint Alerts & Root-Cause Intelligence")

grouped = df.groupby(["location", "category"]).size().reset_index(name="count")
repeat_issues = grouped[grouped["count"] >= 2].sort_values(by="count", ascending=False)

# Root-cause aur solution dictionary (Aap isme AI API bhi jod sakte hain)
solutions = {
    ("Hostel B", "Wi-Fi"): {
        "root_cause": "Hostel B ke access point router par zyada load ya hardware fault.",
        "prevention": "IT Team ko Hostel B ka router replace/upgrade karne ka auto-ticket bhejein."
    },
    ("CS Lab 2", "Hardware"): {
        "root_cause": "Purane system cache aur outdated software configuration.",
        "prevention": "Lab 2 ke sabhi PCs ka weekly maintenance schedule set karein."
    }
}

for _, row in repeat_issues.iterrows():
    loc = row["location"]
    cat = row["category"]
    cnt = row["count"]

    info = solutions.get((loc, cat), {
        "root_cause": f"{loc} mein {cat} se judi system-level dikkat.",
        "prevention": f"{cat} department ko preventive inspection ke liye alert bhejein."
    })

    with st.error(f"**HIGH PRIORITY ALERT:** {loc} — {cat} ({cnt} Repeat Complaints)"):
        st.write(f"**🔍 Root Cause:** {info['root_cause']}")
        st.write(f"**🛡️ Preventive Action:** {info['prevention']}")

st.divider()

# New Complaint Add karne ka feature (Live Demo ke liye)
st.subheader("➕ Test Live: Nayi Complaint Add Karein")
with st.form("new_complaint"):
    new_loc = st.selectbox("Location", ["Hostel B", "Hostel A", "CS Lab 2", "Mess", "Library"])
    new_cat = st.selectbox("Category", ["Wi-Fi", "Hardware", "Water", "Food", "Cleanliness"])
    new_text = st.text_input("Complaint likhein")
    submitted = st.form_submit_button("Submit Complaint")

    if submitted and new_text:
        new_row = pd.DataFrame({
            "id": [len(df) + 101],
            "location": [new_loc],
            "category": [new_cat],
            "complaint_text": [new_text],
            "date": ["2026-11-29"]
        })
        df = pd.concat([df, new_row], ignore_index=True)
        df.to_csv("complaints.csv", index=False)
        st.success("Complaint add ho gayi! Page refresh karke alert check karein.")

# Raw Data Table
st.subheader("📋 Recent Complaints Log")
st.dataframe(df, use_container_width=True)
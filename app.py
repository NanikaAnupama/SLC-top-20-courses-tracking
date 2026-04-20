import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

SHEET_URL = "https://docs.google.com/spreadsheets/d/1R2BIALOGGoMHqEIGdRB0wcCvBBpHAnLvxS6SN18v_Yg/edit?gid=1226606197#gid=1226606197"
WORKSHEET = "SLC-courseTracking"
COLUMNS = ["Course Name", "Awarding Body", "Unit", "Chapter / Scope", "Content Type", "Status"]
CONTENT_TYPES = ["AI Video", "Podcast", "Study Guide", "AI narrated videos"]
UNIT_SCOPE_TYPES = {"Podcast", "Study Guide", "AI narrated videos"}
STATUS_OPTIONS = ["Pending", "In Progress", "Added"]
AWARDING_BODIES = ["ATHE", "Focus Awards", "NCFE", "NCFE CACHE", "Pearson BTEC", "Other"]

st.set_page_config(page_title="SLC Course Asset Tracker", layout="wide")
st.title("SLC Course Asset Tracker")

conn = st.connection("gsheets", type=GSheetsConnection)


def load_data() -> pd.DataFrame:
    df = conn.read(spreadsheet=SHEET_URL, worksheet=WORKSHEET, ttl=0)
    if df is None or df.empty:
        return pd.DataFrame(columns=COLUMNS)
    df = df.dropna(how="all")
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[COLUMNS].fillna("").astype(str)


tab_add, tab_view = st.tabs(["Add Course Content", "View & Filter Courses"])

with tab_add:
    st.subheader("Add a new course content row")

    content_type = st.selectbox("Content Type", CONTENT_TYPES, key="content_type_select")
    scope_locked = content_type in UNIT_SCOPE_TYPES

    awarding_choice = st.selectbox("Awarding Body", AWARDING_BODIES, key="awarding_body_select")

    with st.form("add_course_form", clear_on_submit=True):
        course_name = st.text_input("Course Name")

        if awarding_choice == "Other":
            awarding_body_custom = st.text_input(
                "Awarding Body (please specify)",
                placeholder="Type the awarding body name",
            )
        else:
            awarding_body_custom = ""

        unit = st.text_input("Unit")

        if scope_locked:
            st.text_input(
                "Chapter / Scope",
                value="Entire Unit",
                disabled=True,
                help=f"{content_type} always applies to the Entire Unit.",
            )
            chapter_scope = "Entire Unit"
        else:
            chapter_scope = st.text_input(
                "Chapter / Scope",
                placeholder="e.g., Chapter 1, Entire Unit",
            )

        status = st.selectbox("Status", STATUS_OPTIONS)
        submitted = st.form_submit_button("Add row")

        if submitted:
            awarding_body = (
                awarding_body_custom.strip() if awarding_choice == "Other" else awarding_choice
            )

            if not course_name.strip() or not unit.strip() or not chapter_scope.strip():
                st.error("Course Name, Unit, and Chapter / Scope are required.")
            elif not awarding_body:
                st.error("Please specify the Awarding Body.")
            else:
                existing = load_data()
                new_row = pd.DataFrame(
                    [{
                        "Course Name": course_name.strip(),
                        "Awarding Body": awarding_body,
                        "Unit": unit.strip(),
                        "Chapter / Scope": chapter_scope.strip(),
                        "Content Type": content_type,
                        "Status": status,
                    }]
                )
                updated = pd.concat([existing, new_row], ignore_index=True)
                conn.update(worksheet=WORKSHEET, data=updated)
                st.success(
                    f"Added: {course_name} ({awarding_body}) — {unit} — {chapter_scope} ({content_type})"
                )
                st.cache_data.clear()

with tab_view:
    st.subheader("Course content dashboard")

    df = load_data()

    if df.empty:
        st.info("No data yet. Add rows from the 'Add Course Content' tab.")
    else:
        search = st.text_input("Search Course Name", placeholder="Type to filter by course name...")

        st.sidebar.header("Filters")
        unit_opts = sorted([u for u in df["Unit"].unique() if u])
        ctype_opts = sorted([c for c in df["Content Type"].unique() if c])
        status_opts = sorted([s for s in df["Status"].unique() if s])

        unit_sel = st.sidebar.multiselect("Unit", unit_opts)
        ctype_sel = st.sidebar.multiselect("Content Type", ctype_opts)
        status_sel = st.sidebar.multiselect("Status", status_opts)

        filtered = df.copy()
        if search.strip():
            filtered = filtered[
                filtered["Course Name"].str.contains(
                    search.strip(), case=False, na=False, regex=False
                )
            ]
        if unit_sel:
            filtered = filtered[filtered["Unit"].isin(unit_sel)]
        if ctype_sel:
            filtered = filtered[filtered["Content Type"].isin(ctype_sel)]
        if status_sel:
            filtered = filtered[filtered["Status"].isin(status_sel)]

        st.caption(f"Showing {len(filtered)} of {len(df)} rows")
        st.dataframe(filtered, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Grouped view")

        if filtered.empty:
            st.info("No rows match the current filters.")
        else:
            for course in sorted(filtered["Course Name"].unique()):
                course_df = filtered[filtered["Course Name"] == course]
                with st.expander(f"📘 {course} ({len(course_df)} rows)", expanded=False):
                    for unit_name in sorted(course_df["Unit"].unique()):
                        unit_df = course_df[course_df["Unit"] == unit_name]
                        st.markdown(f"**Unit: {unit_name}**")
                        st.dataframe(
                            unit_df[["Chapter / Scope", "Content Type", "Status"]],
                            use_container_width=True,
                            hide_index=True,
                        )

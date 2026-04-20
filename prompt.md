**System/Role:** You are an expert Python developer specialising in Streamlit frontends and Pandas data manipulation.

**Task:** Build a Streamlit frontend application that acts as an interface for a course asset tracker database. The application must connect to a Google Sheet via this exact URL: `https://docs.google.com/spreadsheets/d/1R2BIALOGGoMHqEIGdRB0wcCvBBpHAnLvxS6SN18v_Yg/edit?gid=1226606197#gid=1226606197`. You must strictly use the worksheet tab named `SLC-courseTracking`. The app must have two separate tabs: "Add Course Content" and "View & Filter Courses".

**Data Structure (Columns):**
* Course Name
* Unit
* Chapter / Scope
* Content Type
* Status

**Tab 1: Add Course Content (Input Form)**
* Create a Streamlit form with input fields for each column.
* "Course Name" and "Unit" must be text inputs.
* "Chapter / Scope" must be a text input (e.g., Chapter 1, Entire Unit).
* "Content Type" must be a dropdown with these exact options: AI Video, Podcast, Study Guide, AI narrated videos.
* *Crucial Logic:* "Podcast", "Study Guide", and "AI narrated videos" apply to the Entire Unit, not specific chapters. If the user selects any of these three, auto-fill or force the "Chapter / Scope" field to state "Entire Unit". 
* "Status" must be a dropdown (e.g., Pending, In Progress, Added).
* When the form is submitted, append this data as a new flat row to the `SLC-courseTracking` tab in the target Google Sheet using `st.connection("gsheets", type=GSheetsConnection)`. 

**Tab 2: View & Filter Courses (Dashboard)**
* Read the flat data from the `SLC-courseTracking` tab into a Pandas dataframe.
* Build a search bar to search for a specific "Course Name".
* Include sidebar filters for "Unit", "Content Type", and "Status".
* Display the filtered dataframe.
* Group the visual output clearly by Course Name and then by Unit using Streamlit expanders (`st.expander`) or grouped dataframes. The underlying data remains flat rows, but the frontend must organise it visually so you see a structured hierarchy.

**Code Requirements:**
* Provide the complete, runnable `app.py` script.
* Include the `requirements.txt` (must include `streamlit`, `pandas`, `st-gsheets-connection`).
* Keep the UI clean. Write concise, highly readable code.

import streamlit as st
import pandas as pd
import random
import io

# --- Constants ---
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
SLOTS = [
    'Period 1', 'Period 2', 'Period 3', 
    'BREAK', 
    'Period 4', 'Period 5', 'Period 6', 
    'LUNCH', 
    'Period 7', 'Period 8'
]

# --- Page Configuration ---
st.set_page_config(
    page_title="School Timetable Maker",
    page_icon="🗓️",
    layout="wide"
)

# --- Session State Initialization ---
if 'subjects' not in st.session_state:
    st.session_state.subjects = [
        {'name': 'Mathematics', 'teacher': 'Mrs. Smith', 'classTag': '10-A', 'periods': 5},
        {'name': 'Physics', 'teacher': 'Dr. Brown', 'classTag': '10-A', 'periods': 4}
    ]

if 'generated_timetable' not in st.session_state:
    st.session_state.generated_timetable = None

# --- Logic Functions ---
def add_subject(name, teacher, class_tag, periods):
    if name and teacher and class_tag:
        st.session_state.subjects.append({
            'name': name,
            'teacher': teacher,
            'classTag': class_tag,
            'periods': periods
        })

def clear_subjects():
    st.session_state.subjects = []
    st.session_state.generated_timetable = None

def generate_timetable():
    if not st.session_state.subjects:
        return

    # Create Pool
    pool = []
    for sub in st.session_state.subjects:
        for _ in range(sub['periods']):
            pool.append(f"{sub['name']}\n({sub['classTag']})\n{sub['teacher']}")

    # Shuffle
    random.shuffle(pool)

    # Fill Grid
    new_schedule = {}
    for day in DAYS:
        day_slots = {}
        for slot in SLOTS:
            if slot == 'BREAK' or slot == 'LUNCH':
                day_slots[slot] = f"--- {slot} ---"
            elif pool:
                day_slots[slot] = pool.pop(0)
            else:
                day_slots[slot] = "FREE"
        new_schedule[day] = day_slots
    
    st.session_state.generated_timetable = new_schedule

# --- Sidebar ---
with st.sidebar:
    st.markdown("### 🗓️ Timetable App")
    st.markdown("---")
    
    st.markdown("#### ➕ Add New Subject")
    with st.form("subject_form", clear_on_submit=True):
        name = st.text_input("Subject Name", placeholder="e.g. Mathematics")
        teacher = st.text_input("Teacher Name", placeholder="e.g. Mrs. Smith")
        class_tag = st.text_input("Class / Section", placeholder="e.g. 10-A")
        periods = st.number_input("Periods Per Week", min_value=1, max_value=40, value=5)
        
        submit_button = st.form_submit_button("Add to List", use_container_width=True)
        if submit_button:
            add_subject(name, teacher, class_tag, periods)
            st.rerun()

    st.markdown("---")
    if st.button("🗑️ Clear All Subjects", use_container_width=True, type="secondary"):
        clear_subjects()
        st.rerun()

# --- Main Content ---
st.title("🗓️ School Timetable Maker")
st.caption("Enter your subjects and teacher details to generate a weekly schedule.")

col1, col2 = st.columns([1, 2])

# --- Column 1: Stats & List ---
with col1:
    st.subheader("📋 Subject List")
    
    if not st.session_state.subjects:
        st.info("No subjects added yet. Use the sidebar to add some!")
    else:
        df_subjects = pd.DataFrame(st.session_state.subjects)
        st.table(df_subjects[['name', 'classTag', 'periods']])
        
        total_periods = sum(s['periods'] for s in st.session_state.subjects)
        max_slots = len(DAYS) * (len(SLOTS) - 2)
        
        st.markdown(f"**Total Periods:** `{total_periods} / {max_slots}`")
        
        if total_periods > max_slots:
            st.warning("Warning: You have more periods than available slots!")

# --- Column 2: Timetable Result ---
with col2:
    header_col, action_col = st.columns([2, 1])
    with header_col:
        st.subheader("📊 Generated Timetable")
    with action_col:
        if st.button("🚀 Generate Timetable", type="primary", use_container_width=True, disabled=not st.session_state.subjects):
            generate_timetable()

    if st.session_state.generated_timetable:
        # Transform dict to DataFrame for display
        timetable_df = pd.DataFrame(st.session_state.generated_timetable)
        timetable_df.index = SLOTS
        
        # Displaying the table
        st.dataframe(
            timetable_df, 
            use_container_width=True,
            height=500
        )
        
        # Download as CSV
        csv = timetable_df.to_csv().encode('utf-8')
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name="school_timetable.csv",
            mime="text/csv",
        )
    else:
        st.info("Click **Generate** to see the schedule", icon="ℹ️")

# --- CSS Styling for better readability ---
st.markdown("""
    <style>
    .stTable { font-size: 0.8rem; }
    [data-testid="stMetricValue"] { font-size: 1.2rem; }
    </style>
    """, unsafe_allow_html=True)
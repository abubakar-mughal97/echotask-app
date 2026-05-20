import streamlit as st
from services.db_client import get_all_tasks, add_task, supabase
from services.groq_client import transcribe_audio, parse_tasks_with_llm

# 1. Page Configuration and Title
st.set_page_config(page_title="EchoTask Kanban", layout="wide")
st.title("EchoTask: Voice To Structured Kanban Engine")
st.caption("AI-powered task management completely developed in Python")

st.markdown("---")

# 2. Audio Input Component Layer
st.subheader("Step 1: Capture Action Items")
audio_file = st.audio_input(
    "Click the microphone below and record your goals, tasks or meeting updates"
)

if audio_file is not None:
    # Extract raw digital audio stream bytes directly from memory buffer
    audio_bytes = audio_file.read()

    # Strict button control gate keeps Groq API requests secure and single-use
    if st.button("✨ Run AI Inference Pipeline", type="primary"):

        # UI Status Spinners block human actions during high-latency network transfers
        with st.spinner("Ears active... Transcribing audio through Groq Whisper..."):
            transcription = transcribe_audio(audio_bytes)

        st.info(f'**Raw Transcript Extracted:** "{transcription}"')

        with st.spinner(
            "Brain active... Parsing unstructured sentences into rigid entities..."
        ):
            extracted_tasks = parse_tasks_with_llm(transcription)

        if extracted_tasks:
            st.success(
                f"Successfully processed {len(extracted_tasks)} individual tasks!"
            )

            # Loop through our nested dictionary list and write each row straight to Postgres
            for task in extracted_tasks:
                add_task(title=task["title"], status=task["status"])

            # CRITICAL: Force Streamlit to instantly clear the view buffers and load fresh rows
            st.rerun()
        else:
            st.warning(
                "Speech captured, but no task assignments could be structurally identified."
            )

st.markdown("---")

# 3. Data Presentation Layer (The Kanban Layout)
st.subheader("Step 2: Interactive Kanban View")

# Fetch current live state from the Postgres cloud engine
try:
    all_tasks = get_all_tasks()
except Exception as e:
    st.error(f"Failed to query database engine: {e}")
    all_tasks = []

# Instantiate 3 distinct visual grid lanes side-by-side
col_todo, col_progress, col_done = st.columns(3)

# LANE A: TO DO
with col_todo:
    st.markdown("### 📌 To Do")
    todo_tasks = [t for t in all_tasks if t["status"] == "To Do"]

    for task in todo_tasks:
        # border=True wraps each dictionary entry in a styled CSS card structure
        with st.container(border=True):
            st.write(task["title"])
            # We push an internal SQL update query right through the card button
            if st.button("➡️ Start Work", key=f"btn_start_{task['id']}"):
                supabase.table("tasks").update({"status": "In Progress"}).eq(
                    "id", task["id"]
                ).execute()
                st.rerun()

# LANE B: IN PROGRESS
with col_progress:
    st.markdown("### ⚡ In Progress")
    progress_tasks = [t for t in all_tasks if t["status"] == "In Progress"]

    for task in progress_tasks:
        with st.container(border=True):
            st.write(task["title"])

            # Divide card interior space evenly for dual navigation buttons
            inner_col1, inner_col2 = st.columns(2)
            with inner_col1:
                if st.button("⬅️ Regress", key=f"btn_back_{task['id']}"):
                    supabase.table("tasks").update({"status": "To Do"}).eq(
                        "id", task["id"]
                    ).execute()
                    st.rerun()
            with inner_col2:
                if st.button("✅ Finish", key=f"btn_done_{task['id']}"):
                    supabase.table("tasks").update({"status": "Done"}).eq(
                        "id", task["id"]
                    ).execute()
                    st.rerun()

# LANE C: DONE
with col_done:
    st.markdown("### 🎉 Done")
    done_tasks = [t for t in all_tasks if t["status"] == "Done"]

    for task in done_tasks:
        with st.container(border=True):
            st.write(task["title"])
            if st.button("🗑️ Wipe Card", key=f"btn_clear_{task['id']}"):
                supabase.table("tasks").delete().eq("id", task["id"]).execute()
                st.rerun()

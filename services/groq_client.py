import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("Groq API key not found in .env file")

client = Groq(api_key=api_key)


def transcribe_audio(audio_bytes: bytes, filename: str = "audio.mp3") -> str:
    """
    send raw audio file to groq whisper model.
    return plain text
    """
    try:
        transcription = client.audio.transcriptions.create(
            file=(filename, audio_bytes),
            model="whisper-large-v3",
            response_format="json",
        )
        # returns a string object
        return transcription.text
    except Exception as e:
        raise RuntimeError(f"Whispepr transcription failed {e}")


def parse_tasks_with_llm(transcribed_text: str) -> list:
    """Process conversational transcriptions using Llama 3.3
    to output tasks dictionaries"""
    system_prompt = (
        "You are a strict task extraction engine. Analyze the provided transcription text "
        "and extract clean, actionable project management tasks.\n\n"
        "Rules:\n"
        "1. You MUST return a JSON object with a single key named 'tasks'.\n"
        "2. The value of 'tasks' must be a list of objects.\n"
        "3. Each task object must contain exactly two fields: 'title' and 'status'.\n"
        "4. 'status' must strictly match one of these values: 'To Do', 'In Progress', or 'Done'.\n"
        "5. If a task status isn't explicitly clear from the audio, default it to 'To Do'.\n\n"
        "Example Format:\n"
        "{\n"
        '  "tasks": [\n'
        '    {"title": "Fix navbar styling issues", "status": "To Do"},\n'
        '    {"title": "Update production server schema", "status": "In Progress"}\n'
        "  ]\n"
        "}"
    )
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Extract the tasks from this transcription: {transcribed_text}"}
            ],
            # forces Groq to validate that the output is JSON
            response_format={"type": "json_object"},
            temperature=0.0 
        )
        # extract raw string
        raw_output = completion.choices[0].message.content
        #read string format into python dict
        data = json.loads(raw_output)
        # return inner list to the interface
        return data.get('tasks', [])
    
    except Exception as e:
        raise RuntimeError(f"LLM task parsing failed: {e}")
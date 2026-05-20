import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


# fetch environment variables
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

if not url or not key:
    raise ValueError("Supabase credentials not found in the .env file.")

supabase: Client = create_client(url, key)


def get_all_tasks():
    response = supabase.table("tasks").select("*").execute()
    return response.data


def add_task(title: str, status: str = "To Do"):
    data = {"title": title, "status": status}
    response = supabase.table("tasks").insert(data).execute()
    return response.data

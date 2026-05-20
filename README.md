---
title: EchoTask Kanban
emoji: 🎙️
colorFrom: indigo
colorTo: purple
sdk: docker
pinned: false
---

# 🎙️ EchoTask: Voice-to-Structured Kanban Engine

An AI-engineered agile project management board that converts unstructured, conversational audio recordings into rigid, database-backed Kanban task cards. Built entirely in Python using a containerized monolithic architecture.

## 🛠️ The Technical Stack
*   **User Interface & Server Core:** Streamlit
*   **AI Inference (Ears):** Groq API Cloud Engine (`whisper-large-v3`)
*   **AI Parsing Engine (Brain):** Groq API Cloud Engine (`llama-3.3-70b-versatile`)
*   **Data Persistence Layer:** Hosted PostgreSQL (Supabase)
*   **Containerization Pipeline:** Docker (`python:3.11-slim`)

## 🧠 Architectural Highlights
*   **Deterministic JSON Mode:** Forces raw conversational LLM tokens into structured JSON structures matching strict operational schema targets.
*   **Layered Caching Execution:** Leverages multi-stage Docker environment locks to prevent system latency overhead on build runs.
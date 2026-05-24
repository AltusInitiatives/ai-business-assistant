# AI Business Assistant

A full-stack AI business assistant that processes incoming customer inquiries through a Make.com webhook, routes them through a FastAPI backend powered by OpenAI, and returns accurate responses using real business data — with high-priority interactions flagged to Slack and all interactions logged to Google Sheets.

---

## Architecture

![Architecture Diagram](docs/ai-business-assistant.png)

The system is organized into three layers:

- **Make.com Scenario** — Receives webhook triggers, sends requests to the FastAPI backend, routes responses based on priority, and logs all interactions
- **FastAPI Backend** — Exposes `/chat`, `/clear`, and `/history` endpoints. The `/chat` endpoint runs a tool-use agent loop powered by OpenAI GPT-4o-mini
- **AI Agent Layer** — The agent has access to four tools and a persistent memory system that maintains conversation context across turns using session IDs

---

## Setup

### Prerequisites
- Python 3.13
- `uv` package manager
- OpenAI API key with available credit
- Make.com account
- ngrok (for exposing the local server to Make.com)

### Installation

```bash
git clone https://github.com/AltusInitiatives/ai-business-assistant.git
cd ai-business-assistant
uv sync
```

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-your-key-here
```

Start the server:

```bash
uv run uvicorn main:app --reload
```

Expose the server to Make.com:

```bash
ngrok http 8000
```

Update the HTTP module URL in your Make.com scenario with the ngrok-provided `https://` URL.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/chat` | Send a message and receive an AI response with tool use and memory |
| `POST` | `/clear` | Clear conversation history for a session |
| `GET` | `/history/{session_id}` | Retrieve full conversation history for a session |

Interactive API documentation is available at `http://localhost:8000/docs` when the server is running.

---

## Tools

The AI agent has access to four tools:

| Tool | Description |
|------|-------------|
| `lookup_contact` | Search contacts by name or company from `data/contacts.json` |
| `get_weather` | Retrieve mock weather data for a city |
| `search_catalog` | Search available services and pricing from `data/catalog.json` |
| `calculate` | Evaluate mathematical expressions |

---

## Example Requests

**Contact lookup with priority detection:**
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Find contact information for Alice Johnson and tell me her priority level",
    "session_id": "session-001"
  }'
```

**Multi-turn conversation (memory test):**
```bash
# Turn 1
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Find Carol White contact info", "session_id": "session-002"}'

# Turn 2 — references prior context without repeating it
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "What is her email address?", "session_id": "session-002"}'
```

**Clear session history:**
```bash
curl -X POST "http://localhost:8000/clear" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "session-001"}'
```

---

## Project Structure

```
ai-business-assistant/
├── main.py              # FastAPI app and agent loop
├── tools.py             # Tool functions and FUNCTION_MAP
├── memory.py            # Session-based conversation persistence
├── ai_client.py         # Unified OpenAI/Anthropic client
├── data/
│   ├── contacts.json    # Contact database
│   ├── catalog.json     # Service catalog
│   └── conversations/   # Session memory files (gitignored)
└── docs/
    └── architecture.png # System architecture diagram
```

---

## Known Limitations

- **Model non-determinism:** GPT-4o-mini occasionally ignores tool results for single-item catalog queries and substitutes its own knowledge. In production, implement response validation and automatic retry when tool results are not reflected in the response.
- **Local memory:** Conversation history is stored as JSON files on disk. For multi-instance or cloud deployments, replace with a database-backed memory layer (e.g. Supabase or Redis).
- **ngrok URL rotation:** The free ngrok plan generates a new URL on every restart, requiring a manual update to the Make.com HTTP module URL each session.
- **Mock weather data:** The `get_weather` tool returns hardcoded data for a fixed set of cities. Replace with a live weather API call for production use.
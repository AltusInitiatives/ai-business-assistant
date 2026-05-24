from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import FUNCTION_MAP
from memory import load_conversation, save_conversation, clear_conversation

load_dotenv()
client = OpenAI()

app = FastAPI(
    title="AI Business Assistant",
    description="Full-stack AI assistant with tool use and memory",
    version="1.0.0"
)

SYSTEM_PROMPT = """You are a helpful AI business assistant for an AI automation consulting company.

You have access to the following tools:
- lookup_contact: Find contact information by name or company
- get_weather: Get current weather for a city  
- calculate: Evaluate mathematical expressions
- search_catalog: Search our service catalog by name or category

Always use tools when the user asks about contacts, weather, calculations, or services.
Be professional, concise, and helpful."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_contact",
            "description": "Look up contact information by person name or company name",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Person name or company name to search for"}
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather conditions for a city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name"}
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Math expression to evaluate"}
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_catalog",
            "description": "Search the company's service catalog. This is the ONLY source of truth for available services and pricing. Always use this tool when asked about services, pricing, or offerings. Never answer service questions from general knowledge — only report what this tool returns.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term for service name or category"}
                },
                "required": ["query"]
            }
        }
    }
]

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"
    system: Optional[str] = None

class ClearRequest(BaseModel):
    session_id: str = "default"

def run_agent(message: str, session_id: str, system: str) -> dict:
    """Run the AI agent with tool use and memory."""
    # Load existing conversation
    history = load_conversation(session_id)
    history.append({"role": "user", "content": message})

    messages = history.copy()
    total_cost = 0.0
    tools_used = []

    while True:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": system}] + messages,
            tools=TOOLS
        )

        msg = response.choices[0].message

        # Estimate cost
        usage = response.usage
        cost = (usage.prompt_tokens / 1_000_000 * 0.15) + \
               (usage.completion_tokens / 1_000_000 * 0.60)
        total_cost += cost

        # No tool calls — final response
        if not msg.tool_calls:
            reply = msg.content
            history.append({"role": "assistant", "content": reply})
            save_conversation(session_id, history)
            return {
                "response": reply,
                "session_id": session_id,
                "tools_used": tools_used,
                "cost": round(total_cost, 8),
                "model": "gpt-4o-mini"
            }

        # Execute tool calls
        messages.append(msg)
        tool_results = []

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            tools_used.append(func_name)

            if func_name in FUNCTION_MAP:
                result = FUNCTION_MAP[func_name](**args)
            else:
                result = {"error": f"Unknown function: {func_name}"}

            tool_results.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        messages.extend(tool_results)


@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        system = request.system or SYSTEM_PROMPT
        result = run_agent(request.message, request.session_id, system)
        
        # Flag high priority contacts
        result["priority"] = "high" if any(
            tool in result["tools_used"] for tool in ["lookup_contact"]
        ) and "high" in str(result["response"]).lower() else "normal"
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear")
async def clear(request: ClearRequest):
    clear_conversation(request.session_id)
    return {"status": "cleared", "session_id": request.session_id}

@app.get("/history/{session_id}")
async def history(session_id: str):
    return {"session_id": session_id, "messages": load_conversation(session_id)}
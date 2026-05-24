import json
import os

def lookup_contact(name: str) -> dict:
    """Look up a contact by name or company."""
    with open("data/contacts.json") as f:
        contacts = json.load(f)
    name_lower = name.lower()
    results = [
        c for c in contacts
        if name_lower in c["name"].lower()
        or name_lower in c["company"].lower()
    ]
    return {"query": name, "results": results, "count": len(results)}

def get_weather(city: str) -> dict:
    """Get mock weather for a city."""
    mock_data = {
        "london": {"temp": 15, "condition": "cloudy", "humidity": 78},
        "tokyo": {"temp": 22, "condition": "sunny", "humidity": 60},
        "new york": {"temp": 18, "condition": "partly cloudy", "humidity": 65},
        "los angeles": {"temp": 24, "condition": "sunny", "humidity": 45},
    }
    city_lower = city.lower()
    if city_lower in mock_data:
        return {"city": city, **mock_data[city_lower]}
    return {"city": city, "error": "City not found in mock data"}

def calculate(expression: str) -> dict:
    """Evaluate a mathematical expression."""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return {"expression": expression, "result": result}
    except Exception as e:
        return {"expression": expression, "error": str(e)}

def search_catalog(query: str) -> dict:
    """Search the product/service catalog."""
    with open("data/catalog.json") as f:
        catalog = json.load(f)
    query_lower = query.lower()
    results = [
        item for item in catalog
        if query_lower in item["name"].lower()
        or query_lower in item["category"].lower()
    ]
    return {"query": query, "results": results, "count": len(results)}

FUNCTION_MAP = {
    "lookup_contact": lookup_contact,
    "get_weather": get_weather,
    "calculate": calculate,
    "search_catalog": search_catalog,
}
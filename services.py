# mcp_servicenow.py
import os, requests
from typing import Optional, Dict, Any
from mcp.server.fastmcp import FastMCP

API_BASE = os.getenv("SN_API_BASE", "https://bot-backend-94bo.onrender.com")
TIMEOUT = int(os.getenv("SN_TIMEOUT_SECS", "30"))
mcp = FastMCP("ServiceNow Tools")

def _post(p, payload): r = requests.post(API_BASE+p, json=payload, timeout=TIMEOUT); r.raise_for_status(); return r.json()
def _get(p):            r = requests.get(API_BASE+p,               timeout=TIMEOUT); r.raise_for_status(); return r.json()
def _put(p, payload):   r = requests.put(API_BASE+p,  json=payload, timeout=TIMEOUT); r.raise_for_status(); return r.json()

@mcp.tool()
def create_ticket(short_description: str, description: str = "", urgency: str = "3", impact: str = "3", category: str = "Software"):
    return _post("/create_ticket", {"short_description": short_description, "impact": impact, "category": category})

@mcp.tool()
def show_status(incident_id: str):
    return _get(f"/show_status/{incident_id}")

@mcp.tool()
def update_ticket(incident_id: str, status: str, message: Optional[str] = None):
    payload = {"status": status}
    if message is not None: payload["message"] = message
    return _put(f"/update_ticket/{incident_id}", payload)

@mcp.tool()
def request_install(user_query: str, chosen_version: Optional[str] = None):
    payload = {"user_query": user_query}
    if chosen_version: payload["chosen_version"] = chosen_version
    return _post("/request_install", payload)

if __name__ == "__main__":
    mcp.run()  # stdio transport for Claude Desktop

"""Calendar agent. Handles Google Calendar operations."""

from google.adk.agents import Agent
import os

from oprina.global_gemini import GlobalGemini
from oprina.sub_agents.calendar import prompt
from oprina.tools.calendar import CALENDAR_TOOLS

calendar_agent = Agent(
    model=GlobalGemini(model=os.getenv("OPRINA_GEMINI_MODEL", "gemini-3.5-flash")),
    name="calendar_agent",
    description="Handles Google Calendar operations including events, scheduling, and availability",
    instruction=prompt.CALENDAR_AGENT_INSTR,
    tools=CALENDAR_TOOLS,
)

# # ADK evaluation framework expects 'root_agent' variable
# root_agent = calendar_agent

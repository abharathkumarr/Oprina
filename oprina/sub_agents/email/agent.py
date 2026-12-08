"""Email agent. Handles Gmail operations using the Gmail API."""

from google.adk.agents import Agent
import os

from oprina.global_gemini import GlobalGemini
from oprina.sub_agents.email import prompt
from oprina.tools.gmail import GMAIL_TOOLS

email_agent = Agent(
    model=GlobalGemini(model=os.getenv("OPRINA_GEMINI_MODEL", "gemini-3.5-flash")),
    name="email_agent",
    description="Handles Gmail operations with direct API access and session state integration",
    instruction=prompt.EMAIL_AGENT_INSTR,
    tools=GMAIL_TOOLS,
)

# # ADK evaluation framework expects 'root_agent' variable
# root_agent = email_agent

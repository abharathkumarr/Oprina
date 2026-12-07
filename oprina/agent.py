"""Oprina root agent - Multimodal voice assistant for Gmail and Calendar."""

# Agent Engine itself runs in us-central1, while current Gemini 3.x models are
# served from the global Vertex endpoint. Set this before ADK constructs its
# google-genai client so the model request uses the correct endpoint.
import os

os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
MODEL_NAME = os.getenv("OPRINA_GEMINI_MODEL", "gemini-3.5-flash")

from google.adk.agents import Agent
from oprina import prompt
from oprina.global_gemini import GlobalGemini
from oprina.sub_agents.email.agent import email_agent
from oprina.sub_agents.calendar.agent import calendar_agent


root_agent = Agent(
    model=GlobalGemini(model=MODEL_NAME),
    name="oprina",
    description="Multimodal voice-enabled Gmail and Calendar assistant",
    instruction=prompt.ROOT_AGENT_INSTR,
    sub_agents=[
        email_agent,
        calendar_agent
    ],
)

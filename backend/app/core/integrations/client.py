"""
Vertex AI Agent client for communicating with deployed Oprina agent.
"""

import os

# Must be set before vertexai/grpc create any channel. See note in app/main.py.
os.environ.setdefault("GRPC_DNS_RESOLVER", "native")

import asyncio
import os
import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, AsyncGenerator
from zoneinfo import ZoneInfo
from vertexai import agent_engines
from google import genai
from google.genai import types as genai_types
import structlog

from app.config import get_settings

logger = structlog.get_logger(__name__)


class VertexAgentClient:
    """Client for communicating with deployed Vertex AI Agent."""
    
    def __init__(self):
        self._agent_app: Optional[Any] = None
        self._initialized = False
        self.settings = get_settings()
        self._agent_id = self.settings.VERTEX_AI_AGENT_ID
        self._use_local_agent = self.settings.USE_LOCAL_AGENT and bool(self.settings.GOOGLE_API_KEY)
        self._gemini_model: Optional[Any] = None
        self._local_runner: Optional[Any] = None
        self._local_sessions: Optional[Any] = None

    def _setup_gemini(self):
        """One-time Gemini setup using new Gen AI SDK with Vertex AI."""
        try:
            
            
            # Get project and location from settings or environment
            project_id = getattr(self.settings, 'GOOGLE_CLOUD_PROJECT', None)
            location = getattr(self.settings, 'GOOGLE_CLOUD_LOCATION', None)  
            
            if not project_id:
                logger.error("GOOGLE_CLOUD_PROJECT must be set for Vertex AI")
                self._gemini_client = None
                return
            
            # Create Vertex AI client using new Gen AI SDK
            self._gemini_client = genai.Client(
                vertexai=True,
                project=project_id,
                location=location
            )
            
            logger.info(f"Gemini client initialized for Vertex AI project: {project_id}, location: {location}")
            
        except Exception as e:
            logger.error(f"Gemini setup failed: {e}")
            self._gemini_client = None
    
    async def initialize(self) -> None:
        """Initialize the agent client."""
        if self._initialized:
            return
        
        try:
            if self._use_local_agent:
                import sys
                from google.adk.runners import Runner
                from google.adk.sessions import InMemorySessionService

                project_root = os.path.abspath(
                    os.path.join(os.path.dirname(__file__), "../../../../")
                )
                if project_root not in sys.path:
                    sys.path.insert(0, project_root)
                os.environ["GOOGLE_API_KEY"] = self.settings.GOOGLE_API_KEY
                # The local ADK tools read OAuth/Supabase settings from the
                # process environment, while the backend settings are loaded
                # from .env by Pydantic. Mirror the required values so local
                # Gmail and Calendar tools can load the connected tokens.
                for env_name in (
                    "SUPABASE_URL",
                    "SUPABASE_SERVICE_KEY",
                    "ENCRYPTION_KEY",
                    "GOOGLE_CLIENT_ID",
                    "GOOGLE_CLIENT_SECRET",
                ):
                    env_value = getattr(self.settings, env_name, "")
                    if env_value:
                        os.environ.setdefault(env_name, env_value)
                os.environ.setdefault(
                    "OPRINA_GEMINI_MODEL", "gemini-flash-lite-latest"
                )
                from oprina.agent import root_agent

                self._local_sessions = InMemorySessionService()
                self._local_runner = Runner(
                    app_name="oprina",
                    agent=root_agent,
                    session_service=self._local_sessions,
                )
                self._initialized = True
                logger.info("Initialized local ADK agent with Gemini API free-tier configuration")
                return

            if not self._agent_id:
                raise ValueError("Vertex AI Agent ID must be configured")
            
            # Get the deployed agent directly by resource ID
            # The agent_engines.get() method handles project/location from the resource ID
            self._agent_app = agent_engines.get(self._agent_id)
            
            self._initialized = True
            logger.info(f"Agent client initialized for agent: {self._agent_id}")
            
        except Exception as e:
            logger.error(f"Failed to initialize agent client: {e}")
            raise
    
    async def create_session(self, user_id: str) -> Dict[str, Any]:
        """Create a new agent session with user context in state."""
        if not self._initialized:
            await self.initialize()
        
        try:
            initial_state = {
                "user:id": user_id,
                "user:backend_url": self.settings.BACKEND_API_URL or "http://localhost:8000",
                "user:session_type": "multi_user",
                "gmail:connected": False,
                "calendar:connected": False,
            }

            if self._use_local_agent:
                session = await self._local_sessions.create_session(
                    app_name="oprina",
                    user_id=user_id,
                    state=initial_state,
                )
                return {
                    "vertex_session_id": session.id,
                    "user_id": user_id,
                    "status": "active",
                }

            # Create the Vertex AI session
            session_response = self._agent_app.create_session(user_id=user_id)
            
            # Set initial session state with user context
            # Update the session with initial state
            # Note: This may vary based on your Vertex AI agent implementation
            # If update_session_state doesn't exist, the session may already have the user_id accessible
            try:
                await self._agent_app.update_session_state(
                    session_id=session_response["id"],
                    state_updates=initial_state
                )
            except AttributeError:
                # If update_session_state method doesn't exist, log and continue
                # The user_id should still be accessible via session.user_id
                logger.info("Session state update method not available, relying on session.user_id")
            
            session_data = {
                "vertex_session_id": session_response["id"],
                "user_id": user_id,
                "status": "active"
            }
            
            logger.info(f"Created agent session {session_response['id']} for user {user_id}")
            return session_data
            
        except Exception as e:
            logger.error(f"Failed to create agent session for user {user_id}: {e}")

    
    async def send_message(
        self, 
        user_id: str, 
        session_id: str, 
        message: str
    ) -> Dict[str, Any]:
        """Send a message to the agent and get response."""
        if not self._initialized:
            await self.initialize()
        
        try:
            if self._use_local_agent:
                direct_response = self._try_local_read_request(user_id, message)
                if direct_response is not None:
                    return {
                        "response": direct_response,
                        "session_id": session_id,
                        "user_id": user_id,
                        "message_sent": message,
                    }

                session = await self._local_sessions.get_session(
                    app_name="oprina",
                    user_id=user_id,
                    session_id=session_id,
                )
                if session is None:
                    session = await self._local_sessions.create_session(
                        app_name="oprina",
                        user_id=user_id,
                        session_id=session_id,
                        state={"user:id": user_id},
                    )

                content = genai_types.Content(
                    role="user",
                    parts=[genai_types.Part(text=message)],
                )
                response_events = []
                async for event in self._local_runner.run_async(
                    user_id=user_id,
                    session_id=session.id,
                    new_message=content,
                ):
                    response_events.append(event)

                full_response = self._process_response_events(response_events)
                if not full_response:
                    full_response = "I couldn’t get a response just now. Please try again."
                return {
                    "response": full_response,
                    "session_id": session_id,
                    "user_id": user_id,
                    "message_sent": message,
                }

            # Send message and get response. Vertex can occasionally return
            # an empty stream even though the agent is healthy; retry once so
            # voice requests do not fail on a transient transport response.
            response_events = list(self._agent_app.stream_query(
                user_id=user_id,
                session_id=session_id,
                message=message
            ))

            if not response_events:
                logger.warning("Agent returned an empty event stream; retrying in a fresh session")
                await asyncio.sleep(0.5)
                retry_session = await self.create_session(user_id)
                response_events = list(self._agent_app.stream_query(
                    user_id=user_id,
                    session_id=retry_session["vertex_session_id"],
                    message=message
                ))
            
            # Process the response events
            full_response = self._process_response_events(response_events)

            # A partial stream may contain only the handoff to a sub-agent.
            # Retry once when no user-facing text was produced so the caller
            # receives the completed Gmail/Calendar result instead of an
            # empty voice response.
            if not full_response and response_events:
                logger.warning("Agent stream ended before a user-facing response; retrying in a fresh session")
                await asyncio.sleep(0.5)
                retry_session = await self.create_session(user_id)
                retry_events = list(self._agent_app.stream_query(
                    user_id=user_id,
                    session_id=retry_session["vertex_session_id"],
                    message=message
                ))
                full_response = self._process_response_events(retry_events)

            if not full_response:
                full_response = "I couldn’t get a response just now. Please try again."
            
            logger.info(f"Sent message to agent session {session_id}")
            
            return {
                "response": full_response,
                "session_id": session_id,
                "user_id": user_id,
                "message_sent": message
            }
            
        except Exception as e:
            logger.error(f"Failed to send message to agent: {e}")
            raise

    def _try_local_read_request(self, user_id: str, message: str) -> Optional[str]:
        """Answer common read-only Gmail/Calendar requests without an LLM hop.

        The free Gemini tier can temporarily return 503 during demand spikes.
        These deterministic paths keep the core demo read flow available while
        preserving the ADK agent for general and mutating requests.
        """
        normalized = message.lower().strip()
        mutation_terms = (
            "send", "reply", "delete", "trash", "archive", "mark", "create",
            "add", "update", "change", "cancel", "schedule", "draft",
        )
        if any(term in normalized for term in mutation_terms):
            return None

        email_terms = ("email", "emails", "gmail", "inbox", "mail")
        read_terms = ("show", "list", "latest", "recent", "last", "read", "check")
        if any(term in normalized for term in ("summarize", "summary", "summarise")):
            # Let the email sub-agent fetch the full message and generate an
            # AI summary instead of returning the deterministic message list.
            return None
        if any(term in normalized for term in email_terms) and any(
            term in normalized for term in read_terms
        ):
            return self._read_recent_gmail(user_id, normalized)

        calendar_terms = ("calendar", "event", "events", "schedule", "meeting")
        if any(term in normalized for term in calendar_terms) and any(
            term in normalized for term in ("today", "upcoming", "next", "show", "list", "what")
        ):
            return self._read_calendar_today(user_id)

        return None

    def _read_recent_gmail(self, user_id: str, normalized_message: str) -> str:
        from oprina.tools.auth_utils import get_gmail_service

        service = get_gmail_service(user_id=user_id)
        if not service:
            return "Gmail is not connected. Please connect Gmail and try again."

        max_results = 5 if ("five" in normalized_message or "5" in normalized_message) else 10
        result = service.users().messages().list(
            userId="me", maxResults=max_results
        ).execute()
        messages = result.get("messages", [])
        if not messages:
            return "You have no recent emails."

        rows = []
        for message in messages[:max_results]:
            details = service.users().messages().get(
                userId="me",
                id=message["id"],
                format="metadata",
                metadataHeaders=["From", "Subject", "Date"],
            ).execute()
            headers = {
                header["name"]: header["value"]
                for header in details.get("payload", {}).get("headers", [])
            }
            rows.append(
                f"From: {headers.get('From', 'Unknown')} | "
                f"Subject: {headers.get('Subject', 'No Subject')}"
            )

        return (
            f"Here are your {len(rows)} most recent emails: "
            + "; ".join(rows)
            + "."
        )

    def _read_calendar_today(self, user_id: str) -> str:
        from oprina.tools.auth_utils import get_calendar_service

        service = get_calendar_service(user_id=user_id)
        if not service:
            return "Calendar is not connected. Please connect Calendar and try again."

        try:
            timezone_name = service.settings().get(
                calendar="primary", setting="timezone"
            ).execute().get("value", "")
        except Exception:
            timezone_name = ""

        try:
            user_timezone = ZoneInfo(timezone_name) if timezone_name else datetime.now().astimezone().tzinfo
        except Exception:
            user_timezone = datetime.now().astimezone().tzinfo

        start = datetime.now(user_timezone).replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        result = service.events().list(
            calendarId="primary",
            timeMin=start.isoformat(),
            timeMax=end.isoformat(),
            maxResults=100,
            singleEvents=True,
            orderBy="startTime",
        ).execute()
        events = result.get("items", [])
        if not events:
            return "No upcoming events found for today."

        rows = []
        for event in events[:5]:
            event_start = event.get("start", {})
            when = event_start.get("dateTime") or event_start.get("date", "")
            location = event.get("location")
            suffix = f" at {location}" if location else ""
            rows.append(f"{event.get('summary', 'Untitled Event')} at {when}{suffix}")
        return f"You have {len(events)} event(s) today: " + "; ".join(rows) + "."
    
    async def stream_message(
        self, 
        user_id: str, 
        session_id: str, 
        message: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Send a message to the agent and stream the response."""
        if not self._initialized:
            await self.initialize()
        
        try:
            if self._use_local_agent:
                result = await self.send_message(user_id, session_id, message)
                yield {
                    "content": result["response"],
                    "session_id": session_id,
                    "user_id": user_id,
                }
                return

            for event in self._agent_app.stream_query(
                user_id=user_id,
                session_id=session_id,
                message=message
            ):
                yield {
                    "event": event,
                    "session_id": session_id,
                    "user_id": user_id
                }
                
                # Small delay to prevent overwhelming
                await asyncio.sleep(0.01)
            
            logger.info(f"Streamed message to agent session {session_id}")
            
        except Exception as e:
            logger.error(f"Failed to stream message to agent: {e}")
            raise
    
    def _process_response_events(self, events: list) -> str:
        """Process response events into a single response string."""
        
        # ADD THIS DEBUG LINE
        logger.info(f"🔍 DEBUG: Processing {len(events)} events")
        
        response_parts = []
        
        for i, event in enumerate(events):
            # ADD THIS DEBUG LINE  
            logger.info(f"🔍 DEBUG: Event {i} type: {type(event)}, content: {str(event)[:200]}...")
            
            extracted_text = self._extract_text_from_event(event)
            
            # ADD THIS DEBUG LINE
            logger.info(f"🔍 DEBUG: Extracted text: '{extracted_text}'")
            
            if extracted_text:
                response_parts.append(extracted_text)
        
        final_response = " ".join(response_parts).strip()

        logger.info(f"🔍 DEBUG: Final response: '{final_response}'")

        optimized_response = self.optimize_for_voice(final_response)
        
        # ADD THIS DEBUG LINE
        logger.info(f"🔍 DEBUG: Final response: '{optimized_response}'")
        
        return optimized_response
    
    def optimize_for_voice(self, text: str) -> str:
        """Make common agent results conversational without a fragile model call."""
        if not text or not text.strip():
            return text

        # The email agent returns a stable, human-readable list. Convert it to
        # the style used in the original demo and avoid exposing internal
        # formatting or depending on a model that may not be enabled in every
        # Google Cloud region.
        email_rows = re.findall(
            r"From:\s*(.*?)\s*\|\s*Subject:\s*(.*?)(?=\n|$)",
            text,
            flags=re.IGNORECASE,
        )
        if email_rows:
            items = "; ".join(f"{sender} about {subject}" for sender, subject in email_rows)
            closing = ""
            if "Just let me know" in text:
                closing = " Just let me know which one you’d like to read."
            return f"Here are your {len(email_rows)} most recent emails: {items}.{closing}"

        return re.sub(r"[*_`]+", "", text).strip()
        

    def _extract_text_from_event(self, event) -> str:
        """Extract clean text from various event formats."""
        try:
            fragments: list[str] = []

            def collect(value: Any, key: str = "") -> None:
                """Collect user-facing text while ignoring tool-call metadata."""
                if value is None:
                    return
                if isinstance(value, str):
                    if value.strip() and key in {"", "text", "result", "content"}:
                        fragments.append(value.strip())
                    return
                if isinstance(value, (int, float, bool)):
                    return
                if isinstance(value, dict):
                    # Function calls contain implementation details and must
                    # never be shown to the user.
                    if "function_call" in value:
                        return
                    if "function_response" in value:
                        collect(value["function_response"], "function_response")
                        return
                    if "response" in value and isinstance(value["response"], dict):
                        collect(value["response"].get("result"), "result")
                    for child_key, child_value in value.items():
                        if child_key not in {"function_call", "function_response", "response"}:
                            collect(child_value, child_key)
                    return
                if isinstance(value, (list, tuple)):
                    for child in value:
                        collect(child, key)
                    return

                # ADK/Vertex objects expose the same structure as attributes.
                for attr in ("text", "content", "parts", "function_response"):
                    if hasattr(value, attr):
                        collect(getattr(value, attr), attr)

            collect(event)

            # Preserve ordering while removing repeated event fragments.
            unique_fragments = list(dict.fromkeys(fragments))
            return " ".join(unique_fragments).strip()
            
        except Exception as e:
            logger.warning(f"Failed to extract text from event: {e}")
            return ""
        
    
    async def health_check(self) -> bool:
        """Check if the agent is healthy and responding."""
        try:
            if not self._initialized:
                await self.initialize()
            
            # Simple health check - just verify agent is accessible
            return self._agent_app is not None
            
        except Exception as e:
            logger.error(f"Agent health check failed: {e}")
            return False


# Global agent client instance
agent_client = VertexAgentClient()

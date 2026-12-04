"""
Vertex AI Agent client for communicating with deployed Oprina agent.
"""

import os

# Must be set before vertexai/grpc create any channel. See note in app/main.py.
os.environ.setdefault("GRPC_DNS_RESOLVER", "native")

import asyncio
import re
from typing import Optional, Dict, Any, AsyncGenerator
from vertexai import agent_engines
from google import genai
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
        self._gemini_model: Optional[Any] = None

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
            # Create the Vertex AI session
            session_response = self._agent_app.create_session(user_id=user_id)
            
            # Set initial session state with user context
            initial_state = {
                "user:id": user_id,
                "user:backend_url": self.settings.BACKEND_API_URL or "http://localhost:8000",
                "user:session_type": "multi_user",
                "gmail:connected": False,
                "calendar:connected": False,
            }
            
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
            # Send message and get response
            response_events = []
            
            for event in self._agent_app.stream_query(
                user_id=user_id,
                session_id=session_id,
                message=message
            ):
                response_events.append(event)
            
            # Process the response events
            full_response = self._process_response_events(response_events)
            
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

"""ADK Gemini model configured for the global Vertex endpoint."""

import os
from functools import cached_property

from google.adk.models.google_llm import Gemini
from google.genai import Client, types


class GlobalGemini(Gemini):
    """Use Gemini through the global Vertex endpoint from Agent Engine."""

    @cached_property
    def api_client(self) -> Client:
        return Client(
            vertexai=True,
            project=os.environ["GOOGLE_CLOUD_PROJECT"],
            location="global",
            http_options=types.HttpOptions(headers=self._tracking_headers),
        )

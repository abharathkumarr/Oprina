"""ADK Gemini model configured for the global Vertex endpoint."""

import os
from functools import cached_property

from google.adk.models.google_llm import Gemini
from google.genai import Client, types


class GlobalGemini(Gemini):
    """Use Vertex globally or the Gemini API free tier when configured."""

    @cached_property
    def api_client(self) -> Client:
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            return Client(api_key=api_key)

        return Client(
            vertexai=True,
            project=os.environ["GOOGLE_CLOUD_PROJECT"],
            location="global",
            http_options=types.HttpOptions(headers=self._tracking_headers),
        )

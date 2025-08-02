import google.generativeai as genai
import base64
import json
import numpy as np
from typing import Dict
import cv2

SYSTEM_PROMPT = """You are an expert video frame analyzer. Analyze the provided image frame and return a JSON response with the following structure:
{{
    "actions": ["action1", "action2", ...],
    "agents": ["agent1", "agent2", ...],
    "objects": ["object1", "object2", ...],
    "scenes": ["scene1", "scene2", ...]
}}

Guidelines:
- Actions: Describe what is happening (verbs/activities)
- Agents: Identify who/what is performing actions (people, animals, entities)
- Objects: List visible objects, tools, items in the scene
- Scenes: Describe the setting, location, environment

Context about this video: {context_prompt}

Be specific but concise. Return only valid JSON.
"""

class GeminiFrameAnalyzer:
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def encode_frame(self, frame: np.ndarray) -> str:
        """Encode frame to base64 for API transmission"""
        _, buffer = cv2.imencode(".jpeg", frame)
        return base64.b64encode(buffer).decode("utf-8")

    async def analyze_frame(self, frame: np.ndarray, context_prompt: str) -> Dict:
        """Analyze single frame using Gemini"""
        encoded_frame = self.encode_frame(frame)
        prompt = SYSTEM_PROMPT.format(context_prompt=context_prompt)
        
        response = await self.model.generate_content_async([
            prompt,
            {
                "mime_type": "image/jpeg",
                "data": encoded_frame
            }
        ])
        
        # Extract the JSON from the response text
        text_response = response.text
        json_start = text_response.find('{')
        json_end = text_response.rfind('}') + 1
        json_string = text_response[json_start:json_end]
        
        return json.loads(json_string)
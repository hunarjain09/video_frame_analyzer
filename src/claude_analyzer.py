import anthropic
import base64
import json
import numpy as np
from typing import Dict
import cv2

SYSTEM_PROMPT_LINES = [
    "You are an expert video frame analyzer. Analyze the provided image frame and return a JSON response with the following structure:",
    "{{",
    "    \"actions\": [\"action1\", \"action2\", ...],",
    "    \"agents\": [\"agent1\", \"agent2\", ...],",
    "    \"objects\": [\"object1\", \"object2\", ...],",
    "    \"scenes\": [\"scene1\", \"scene2\", ...]",
    "}}",
    "",
    "Guidelines:",
    "- Actions: List or describe what actions, verbs, activities are happening in the scene",
    "- Agents: List or describe who/what people, animals, agents are present in the scene",
    "- Objects: List or describe what objects, tools, items are present in the scene",
    "- Scenes: List or describe the setting, location, environment, background of the scene",
    "",
    "Context about this video: {context_prompt}",
    "",
    "Be specific but concise. Try to use individual words in the output lists, but short passages are acceptable when necessary. Return only valid JSON."
]

SYSTEM_PROMPT = "\n".join(SYSTEM_PROMPT_LINES)

class ClaudeFrameAnalyzer:
    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022"):
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.model = model

    def encode_frame(self, frame: np.ndarray) -> str:
        """Encode frame to base64 for API transmission"""
        _, buffer = cv2.imencode(".jpeg", frame)
        return base64.b64encode(buffer).decode("utf-8")

    async def analyze_frame(self, frame: np.ndarray, context_prompt: str) -> Dict:
        """Analyze single frame using Claude"""
        encoded_frame = self.encode_frame(frame)
        message = await self.client.messages.create(
            model=self.model,
            max_tokens=1000,
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": encoded_frame
                        }
                    },
                    {
                        "type": "text",
                        "text": SYSTEM_PROMPT.format(context_prompt=context_prompt)
                    }
                ]
            }]
        )
        response_text = message.content[0].text
        
        if not response_text.strip():
            print("ERROR: Empty response from Claude")
            return {"actions": [], "agents": [], "objects": [], "scenes": []}
        
        # Handle JSON wrapped in markdown code blocks
        if response_text.strip().startswith("```json"):
            # Extract JSON from code block
            json_start = response_text.find("```json") + 7
            json_end = response_text.rfind("```")
            if json_end > json_start:
                response_text = response_text[json_start:json_end].strip()
        elif response_text.strip().startswith("```"):
            # Extract JSON from generic code block
            json_start = response_text.find("```") + 3
            json_end = response_text.rfind("```")
            if json_end > json_start:
                response_text = response_text[json_start:json_end].strip()
        
        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            print(f"ERROR: Invalid JSON from Claude: {e}")
            print(f"Response was: {response_text}")
            return {"actions": [], "agents": [], "objects": [], "scenes": []}
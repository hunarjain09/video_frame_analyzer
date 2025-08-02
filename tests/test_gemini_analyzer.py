import pytest
from unittest.mock import AsyncMock, patch
from src.gemini_analyzer import GeminiFrameAnalyzer
import numpy as np

@pytest.mark.asyncio
async def test_gemini_frame_analyzer():
    with patch('google.generativeai.GenerativeModel.generate_content_async') as mock_generate_content:
        mock_generate_content.return_value = AsyncMock()
        mock_generate_content.return_value.text = '{"actions": ["test"], "agents": [], "objects": [], "scenes": []}'

        analyzer = GeminiFrameAnalyzer(api_key="test_key")
        frame = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
        result = await analyzer.analyze_frame(frame, "test context")

        assert "actions" in result
        assert result["actions"] == ["test"]
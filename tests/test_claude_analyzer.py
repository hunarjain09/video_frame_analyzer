import pytest
from unittest.mock import AsyncMock, patch
from src.claude_analyzer import ClaudeFrameAnalyzer
import numpy as np
import anthropic

@pytest.mark.asyncio
async def test_claude_frame_analyzer():
    with patch('anthropic.AsyncAnthropic') as MockAnthropic:
        # Configure the mock client and its messages.create method
        mock_client_instance = MockAnthropic.return_value
        mock_client_instance.messages.create = AsyncMock() # Make create method an AsyncMock
        mock_client_instance.messages.create.return_value.content = [AsyncMock()]
        mock_client_instance.messages.create.return_value.content[0].text = '{"actions": ["test"], "agents": [], "objects": [], "scenes": []}'

        analyzer = ClaudeFrameAnalyzer(api_key="test_key")
        frame = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
        result = await analyzer.analyze_frame(frame, "test context")

        assert "actions" in result
        assert result["actions"] == ["test"]

        # Verify that the create method was called
        mock_client_instance.messages.create.assert_called_once()
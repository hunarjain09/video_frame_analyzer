from .claude_analyzer import ClaudeFrameAnalyzer
from .gemini_analyzer import GeminiFrameAnalyzer

def get_analyzer(provider: str, api_key: str, model: str):
    if provider == "anthropic":
        print("Using Claude")
        return ClaudeFrameAnalyzer(api_key, model)
    elif provider == "gemini":
        return GeminiFrameAnalyzer(api_key, model)
    else:
        raise ValueError(f"Unknown provider: {provider}")
        
import argparse
import asyncio
import json
import os
from pathlib import Path
from src.annotation_generator import AnnotationGenerator

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    # python-dotenv not installed, skip loading .env file
    pass

async def main():
    parser = argparse.ArgumentParser(description="Video Frame Analysis System")
    parser.add_argument("video_path", help="Path to input video file")
    parser.add_argument("--output", "-o", help="Output JSON file path")
    parser.add_argument("--sampling-rate", "-s", type=float, default=0.46, help="Frame sampling rate in seconds")
    parser.add_argument("--context", "-c", required=True, help="Context prompt describing the video content")
    parser.add_argument("--provider", choices=["anthropic", "gemini"], default="gemini", help="API provider to use")
    parser.add_argument("--api-key", help="API key for the chosen provider")
    parser.add_argument("--model", help="Model to use for the chosen provider")

    args = parser.parse_args()

    if args.provider == "anthropic":
        api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
        model = args.model or "claude-opus-4-20250514"
        if not api_key:
            raise ValueError("Anthropic API key must be provided via --api-key argument or ANTHROPIC_API_KEY environment variable")
    else: # gemini
        api_key = args.api_key or os.environ.get("GEMINI_API_KEY")
        model = args.model or "gemini-1.5-flash"
        if not api_key:
            raise ValueError("Gemini API key must be provided via --api-key argument or GEMINI_API_KEY environment variable")

    generator = AnnotationGenerator(
        video_filename=os.path.basename(args.video_path),
        context_prompt=args.context,
        api_key=api_key,
        model=model,
        provider=args.provider
    )

    result = await generator.process_video(args.video_path, args.sampling_rate)

    output_path = args.output
    if not output_path:
        base, _ = os.path.splitext(args.video_path)
        output_path = f"{base}_annotations.json"

    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Annotations saved to {output_path}")

if __name__ == "__main__":
    asyncio.run(main())
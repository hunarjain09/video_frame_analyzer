# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a video frame analysis system that extracts frames from videos and analyzes them using AI models (Claude or Gemini) to generate structured JSON annotations. The system processes videos by extracting frames at specified intervals and sending them to AI APIs for analysis.

## Core Architecture

The system follows a modular architecture with clear separation of concerns:

- **Main Entry Point**: `main.py` - CLI interface and orchestration
- **Core Processing**: `src/annotation_generator.py` - Main processing pipeline with batching and resumption
- **Video Extraction**: `src/video_extractor.py` - Handles video frame extraction using OpenCV
- **AI Analysis**: 
  - `src/claude_analyzer.py` - Anthropic Claude API integration
  - `src/gemini_analyzer.py` - Google Gemini API integration
  - `src/analyzer_factory.py` - Factory pattern for analyzer selection
- **Configuration**: `src/utils/config.py` - Configuration management from YAML
- **Error Handling**: `src/utils/exceptions.py` - Custom exception classes

## Key Processing Flow

1. Video frames are extracted and saved to `{video_name}_frames/` directory
2. Frame metadata is stored in `frames_metadata.json` for resumption
3. Frames are processed in batches with concurrent API calls
4. Results are incrementally saved to `analysis_results.json` for fault tolerance
5. Final annotations are compiled and saved as `{video_name}_annotations.json`

## Development Commands

### Installation
```bash
pip install -r requirements.txt
# or for development installation
pip install -e .
```

### Running the System
```bash
# Basic usage with Gemini (default)
python main.py video.mp4 --context "Describe the content" --provider gemini

# Using Claude/Anthropic
python main.py video.mp4 --context "Describe the content" --provider anthropic

# With custom sampling rate and output
python main.py video.mp4 -c "Context" -s 1.0 -o custom_output.json
```

### Testing
```bash
# Run all tests
pytest

# Run specific test modules
pytest tests/test_claude_analyzer.py
pytest tests/test_gemini_analyzer.py
pytest tests/test_video_extractor.py
pytest tests/test_integration.py
```

### Environment Setup
Set appropriate API keys:
```bash
export ANTHROPIC_API_KEY="your-anthropic-key"
export GEMINI_API_KEY="your-gemini-key"
```

## Configuration

The system uses `config/config.yaml` for default settings:
- Claude model and token limits
- Processing parameters (sampling rate, concurrency, retries)
- Output format preferences

## Key Implementation Details

- **Fault Tolerance**: Processing can be resumed if interrupted - existing frames and partial results are reused
- **Batching**: Frames are processed in configurable batches to manage API rate limits
- **Concurrency**: Multiple API requests are made concurrently (default: 5 concurrent requests)
- **Error Handling**: Robust error handling with retry logic for API failures
- **State Management**: Comprehensive metadata tracking for frame extraction and analysis progress

## File Organization

- `src/` - All source code modules
- `tests/` - Pytest test suite with async test support
- `config/` - Configuration files
- Generated directories:
  - `{video_name}_frames/` - Extracted frame images and metadata
  - `{video_name}_annotations.json` - Final output annotations

## Testing Configuration

The project uses pytest with async support configured via `pytest.ini`. Tests cover individual analyzers, video extraction, and full integration scenarios.
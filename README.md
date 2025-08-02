# Video Frame Analysis System

This project analyzes video frames using either the Gemini or Anthropic AI APIs to generate structured JSON annotations.

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd video_frame_analyzer
   ```

2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1.  **Set your API key:**

    Set the appropriate environment variable for your chosen provider:

    *   For Gemini:
        ```bash
        export GEMINI_API_KEY="your-gemini-api-key"
        ```
    *   For Anthropic:
        ```bash
        export ANTHROPIC_API_KEY="your-anthropic-api-key"
        ```

2.  **Run the analysis:**

    Execute the `main.py` script with the path to your video file, a context prompt, and your chosen provider:

    ```bash
    python main.py /path/to/your/video.mp4 --context "A description of the video content" --provider [gemini|anthropic]
    ```

    *   The `--provider` argument is optional and defaults to `gemini`.
    *   You can also provide the API key directly using the `--api-key` argument.
    *   The output will be saved to a JSON file with the same name as the video, but with an `_annotations.json` suffix.
    *   You can specify a different output file with the `--output` or `-o` flag.
    *   You can change the sampling rate with the `--sampling-rate` or `-s` flag.
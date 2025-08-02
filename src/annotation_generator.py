import asyncio
import json
import os
import cv2
from typing import Dict, List
from .video_extractor import VideoFrameExtractor
from .analyzer_factory import get_analyzer
from .utils.exceptions import VideoProcessingError

class AnnotationGenerator:
    def __init__(self, video_filename: str, context_prompt: str, api_key: str, model: str, provider: str):
        self.video_filename = video_filename
        self.context_prompt = context_prompt
        self.annotations = []
        self.analyzer = get_analyzer(provider, api_key, model)

    async def process_video(self, video_path: str, sampling_rate: float = 0.46, batch_size: int = 10) -> Dict:
        """Complete video processing pipeline with batching"""
        try:
            video_extractor = VideoFrameExtractor(video_path, sampling_rate)
            
            # Create frames directory
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            frames_dir = f"{video_name}_frames"
            metadata_path = os.path.join(frames_dir, "frames_metadata.json")
            
            # Check if frames already exist
            if os.path.exists(frames_dir) and os.path.exists(metadata_path):
                print(f"Found existing frames directory: {frames_dir}")
                with open(metadata_path, 'r') as f:
                    frame_metadata = json.load(f)
                print(f"Using existing {len(frame_metadata)} extracted frames")
            else:
                # Extract and save all frames first
                print(f"Extracting frames for the first time...")
                metadata_path = video_extractor.extract_and_save_frames(frames_dir)
                with open(metadata_path, 'r') as f:
                    frame_metadata = json.load(f)
            
            video_metadata = video_extractor.get_video_metadata()
            
            # Check for existing results
            results_file = os.path.join(frames_dir, "analysis_results.json")
            if os.path.exists(results_file):
                with open(results_file, 'r') as f:
                    existing_results = json.load(f)
                
                # Get set of processed frame indices
                processed_frame_indices = set()
                for result in existing_results:
                    processed_frame_indices.add(result["frame_index"])
                
                print(f"Found {len(existing_results)} existing results")
                print(f"Processed frame indices: {sorted(list(processed_frame_indices))}")
            else:
                existing_results = []
                processed_frame_indices = set()
            
            # Process frames in batches
            total_frames = len(frame_metadata)
            
            # Filter out already processed frames
            frames_to_process = []
            for frame_info in frame_metadata:
                if frame_info["index"] not in processed_frame_indices:
                    frames_to_process.append(frame_info)
            
            if not frames_to_process:
                print("All frames have been processed!")
                self.annotations = sorted(existing_results, key=lambda x: x["timestamp"])
                video_metadata["annotation_count"] = len(self.annotations)
                return self.generate_json_output(video_metadata)
            
            print(f"Need to process {len(frames_to_process)} remaining frames out of {total_frames} total")
            
            for batch_start in range(0, len(frames_to_process), batch_size):
                batch_end = min(batch_start + batch_size, len(frames_to_process))
                batch_frames = frames_to_process[batch_start:batch_end]
                
                batch_frame_indices = [f["index"] for f in batch_frames]
                print(f"Processing batch {batch_start//batch_size + 1}: frame indices {batch_frame_indices} ({len(frames_to_process) - batch_end} remaining)")
                
                batch_results = []
                for i, frame_info in enumerate(batch_frames):
                    frame_path = frame_info["path"]
                    timestamp = frame_info["timestamp"]
                    
                    # Load frame from disk
                    frame = cv2.imread(frame_path)
                    if frame is None:
                        print(f"Warning: Could not load frame {frame_path}")
                        continue
                    
                    print(f"  Processing frame {frame_info['index']} at {timestamp:.2f}s")
                    
                    # Retry logic for individual frame processing
                    max_retries = 3
                    retry_count = 0
                    result = None
                    success = False
                    
                    while retry_count < max_retries:
                        try:
                            result = await self.analyzer.analyze_frame(frame, self.context_prompt)
                            success = True
                            break  # Success, exit retry loop
                        except Exception as e:
                            retry_count += 1
                            if "rate_limit" in str(e).lower() or "429" in str(e):
                                wait_time = min(60 * retry_count, 300)  # Exponential backoff, max 5 minutes
                                print(f"    Rate limit hit. Waiting {wait_time} seconds before retry {retry_count}/{max_retries}")
                                await asyncio.sleep(wait_time)
                            elif retry_count < max_retries:
                                print(f"    Error processing frame: {e}. Retrying {retry_count}/{max_retries}")
                                await asyncio.sleep(5)
                            else:
                                print(f"    Failed to process frame after {max_retries} attempts: {e}")
                                print(f"    Skipping frame {frame_info['index']} - it will be retried in the next run")
                    
                    # Only add to results if processing was successful
                    if success and result is not None:
                        frame_result = {
                            "timestamp": timestamp,
                            "frame_index": frame_info["index"],
                            **result
                        }
                        batch_results.append(frame_result)
                    
                    # Wait between requests
                    if i < len(batch_frames) - 1:
                        await asyncio.sleep(1)
                
                # Append batch results to existing results
                existing_results.extend(batch_results)
                
                # Save intermediate results after each batch
                with open(results_file, 'w') as f:
                    json.dump(existing_results, f, indent=2)
                
                print(f"Batch completed. {len(existing_results)} frames processed total.")
                
                # Wait between batches
                if batch_end < len(frames_to_process):
                    print("Waiting 5 seconds before next batch...")
                    await asyncio.sleep(5)
            
            # Set annotations for final output, sorted by timestamp
            self.annotations = sorted(existing_results, key=lambda x: x["timestamp"])
            video_metadata["annotation_count"] = len(self.annotations)
            
            return self.generate_json_output(video_metadata)
            
        except Exception as e:
            raise VideoProcessingError(f"Error processing video: {e}")


    def generate_json_output(self, metadata: Dict) -> Dict:
        """Generate final JSON structure matching required format"""
        
        def format_annotations_for_output(annotations: List[Dict]) -> List[List]:
            """Convert annotations to match the required output format"""
            formatted = []
            for annotation in annotations:
                frame_data = [
                    annotation["timestamp"],
                    annotation.get("actions", []),
                    annotation.get("agents", []),
                    annotation.get("objects", []),
                    annotation.get("scenes", [])
                ]
                formatted.append(frame_data)
            return formatted

        return {
            "metadata": metadata,
            "annotations": format_annotations_for_output(self.annotations)
        }
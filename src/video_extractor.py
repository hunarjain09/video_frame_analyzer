import cv2
import numpy as np
import os
import json
from typing import List, Tuple, Dict
from .utils.exceptions import FrameExtractionError

class VideoFrameExtractor:
    def __init__(self, video_path: str, sampling_rate: float = 0.46):
        self.video_path = video_path
        self.sampling_rate = sampling_rate
        self.fps = None
        self.duration = None
        self.frame_count = None

    def extract_frames(self) -> List[Tuple[float, np.ndarray]]:
        """Extract frames at specified sampling rate"""
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            raise FrameExtractionError(f"Error opening video file: {self.video_path}")
        self.fps = cap.get(cv2.CAP_PROP_FPS)
        frame_interval = max(1, int(self.fps * self.sampling_rate))
        frames = []
        frame_number = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if frame_number % frame_interval == 0:
                timestamp = frame_number / self.fps
                frames.append((timestamp, frame))
            frame_number += 1
        cap.release()
        return frames

    def extract_and_save_frames(self, output_dir: str) -> str:
        """Extract frames and save them to a directory, return metadata file path"""
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            raise FrameExtractionError(f"Error opening video file: {self.video_path}")
        
        self.fps = cap.get(cv2.CAP_PROP_FPS)
        frame_interval = max(1, int(self.fps * self.sampling_rate))
        
        frame_metadata = []
        frame_number = 0
        saved_frame_index = 0
        
        print(f"Extracting frames to {output_dir}...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            if frame_number % frame_interval == 0:
                timestamp = frame_number / self.fps
                frame_filename = f"frame_{saved_frame_index:06d}.jpg"
                frame_path = os.path.join(output_dir, frame_filename)
                
                # Save frame as JPEG
                cv2.imwrite(frame_path, frame)
                
                frame_metadata.append({
                    "index": saved_frame_index,
                    "timestamp": timestamp,
                    "filename": frame_filename,
                    "path": frame_path
                })
                
                saved_frame_index += 1
                
            frame_number += 1
        
        cap.release()
        
        # Save metadata
        metadata_path = os.path.join(output_dir, "frames_metadata.json")
        with open(metadata_path, "w") as f:
            json.dump(frame_metadata, f, indent=2)
        
        print(f"Extracted {saved_frame_index} frames")
        return metadata_path

    def get_video_metadata(self) -> Dict:
        """Get video metadata (fps, duration, frame count, etc.)"""
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            raise FrameExtractionError(f"Error opening video file: {self.video_path}")
        self.fps = cap.get(cv2.CAP_PROP_FPS)
        self.frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.duration = self.frame_count / self.fps
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()
        return {
            "video_filename": self.video_path,
            "duration": self.duration,
            "fps": self.fps,
            "frame_count": self.frame_count,
            "width": width,
            "height": height,
            "sampling_rate": self.sampling_rate,
        }
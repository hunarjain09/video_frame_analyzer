import pytest
import numpy as np
import cv2
import os
from src.video_extractor import VideoFrameExtractor

@pytest.fixture
def dummy_video_file(tmpdir):
    path = os.path.join(str(tmpdir), "test.mp4")
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(path, fourcc, 1, (10, 10))
    for _ in range(10):
        frame = np.random.randint(0, 256, (10, 10, 3), dtype=np.uint8)
        out.write(frame)
    out.release()
    return path

def test_video_frame_extractor(dummy_video_file):
    extractor = VideoFrameExtractor(dummy_video_file, sampling_rate=0.5)
    frames = extractor.extract_frames()
    assert len(frames) == 10

    metadata = extractor.get_video_metadata()
    assert metadata["fps"] == 1.0
    assert metadata["frame_count"] == 10
    assert metadata["duration"] == 10.0
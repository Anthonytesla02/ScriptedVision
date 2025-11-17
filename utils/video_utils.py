import os
import ffmpeg
from pathlib import Path


def combine_frames_to_video(
    frames_dir: str,
    output_path: str,
    framerate: float = 1.0,
    fps: int = 24
) -> str:
    frame_pattern = os.path.join(frames_dir, "frame_%03d.png")
    
    (
        ffmpeg
        .input(frame_pattern, framerate=framerate)
        .filter('fps', fps=fps)
        .output(output_path, vcodec='libx264', pix_fmt='yuv420p')
        .overwrite_output()
        .run(capture_stdout=True, capture_stderr=True, quiet=True)
    )
    
    return output_path


def add_audio_to_video(
    video_path: str,
    audio_path: str,
    output_path: str
) -> str:
    video = ffmpeg.input(video_path)
    audio = ffmpeg.input(audio_path)
    
    (
        ffmpeg
        .output(
            video, audio,
            output_path,
            vcodec='copy',
            acodec='aac',
            shortest=None
        )
        .overwrite_output()
        .run(capture_stdout=True, capture_stderr=True, quiet=True)
    )
    
    return output_path


def cleanup_temp_files(temp_dir: str):
    if os.path.exists(temp_dir):
        for file in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, file)
            try:
                if os.path.isfile(file_path):
                    os.unlink(file_path)
            except Exception:
                pass

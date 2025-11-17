# AI Video Generator

A production-ready AI-powered video generator that creates professional animated videos from scripts using Gemini for image generation and ElevenLabs for audio synthesis.

## Overview

This Streamlit application implements a fully automated pipeline that:
- Splits scripts into sentences using NLTK
- Generates unique AI images for each sentence using Gemini
- Automatically extracts text snippets for overlays
- Composes 1080x1920 frames with alternating image/text layouts
- Generates natural-sounding narration with ElevenLabs
- Assembles final video with synchronized audio using FFmpeg

## Features

### Core Functionality
- **Script Input**: Text area for entering video scripts
- **6 Animation Styles**: Minimal Sketch, Doodle, Watercolor, Comic, Line Art, Abstract
- **9 Voice Options**: Rachel, Adam, Antoni, Arnold, Bella, Domi, Elli, Josh, Sam
- **Real-time Progress Tracking**: Visual progress bar and status updates
- **Download Functionality**: Direct download of final MP4 video

### Production-Ready Features
- **Intelligent Rate Limiting**: Configurable delays between API calls (1-10 seconds)
- **Exponential Backoff**: Automatic retry logic for API failures
- **Error Handling**: Comprehensive error messages with recovery suggestions
- **Temporary File Cleanup**: Automatic cleanup of intermediate files
- **Video Quality Controls**: Adjustable frame duration (1-5 seconds) and FPS (24-60)

## Technical Architecture

### Project Structure
```
├── app.py                          # Main Streamlit application
├── services/
│   ├── gemini_service.py          # Gemini image generation with rate limiting
│   ├── elevenlabs_service.py      # ElevenLabs audio synthesis
│   └── frame_composer.py          # Frame composition with Pillow
├── utils/
│   ├── text_utils.py              # Text processing and snippet extraction
│   ├── rate_limiter.py            # Rate limiting and retry logic
│   └── video_utils.py             # FFmpeg video assembly
└── outputs/                        # Generated videos
```

### Key Components

#### 1. Text Processing (`utils/text_utils.py`)
- NLTK sentence tokenization
- Auto text snippet extraction:
  - Extracts first clause before commas/semicolons
  - Removes filler words
  - Keeps 4-6 key words for optimal readability
  - Fallback to first 4 words if extraction fails

#### 2. Image Generation (`services/gemini_service.py`)
- Gemini 2.0 Flash Exp model
- 6 pre-configured style prompts
- Base64 decoding of inline image data
- Rate limiting with configurable delays
- Exponential backoff retry logic (up to 5 attempts)

#### 3. Audio Generation (`services/elevenlabs_service.py`)
- ElevenLabs text-to-speech API
- Voice name to ID mapping for 9 voices
- MP3 output format (44.1kHz, 128kbps)
- Retry logic with exponential backoff

#### 4. Frame Composition (`services/frame_composer.py`)
- 1080x1920 vertical canvas
- 540px image panels
- Alternating left/right layout
- Auto-wrapped text overlays
- DejaVu Sans Bold font

#### 5. Video Assembly (`utils/video_utils.py`)
- FFmpeg frame compilation
- Configurable framerate and FPS
- Audio synchronization
- H.264 encoding with YUV420p pixel format

## Usage

### 1. Enter API Keys
- Gemini API Key: Get from https://ai.google.dev/
- ElevenLabs API Key: Get from https://elevenlabs.io/

### 2. Configure Settings
- **Animation Style**: Choose from 6 visual styles
- **Voice**: Select narrator voice
- **Delay Between API Calls**: Adjust to avoid rate limits (default: 3 seconds)
- **Frame Duration**: Control how long each frame displays (default: 2 seconds)
- **Output FPS**: Video playback smoothness (default: 24 fps)

### 3. Enter Script
Paste your script in the text area. Each sentence will become one video frame.

### 4. Generate Video
Click "Generate Video" and monitor progress through:
- Image generation progress
- Frame composition status
- Audio synthesis
- Video assembly

### 5. Download
Once complete, download your MP4 video.

## Rate Limiting Strategy

The application implements multiple layers of rate limiting to prevent API quota issues:

1. **Configurable Delays**: 1-10 second delays between Gemini API calls (adjustable in UI)
2. **Exponential Backoff**: Automatic retry with increasing delays (2s, 4s, 8s, 16s, 30s)
3. **Request Queuing**: Sequential processing ensures controlled API usage
4. **Error Recovery**: Clear error messages with suggestions to increase delays

### Recommended Settings for Different Script Lengths
- **Short scripts (1-5 sentences)**: 2-3 second delay
- **Medium scripts (6-15 sentences)**: 3-5 second delay
- **Long scripts (16+ sentences)**: 5-10 second delay

## Dependencies

### Python Packages
- streamlit: Web application framework
- nltk: Natural language processing
- Pillow (PIL): Image manipulation
- google-generativeai: Gemini API client
- elevenlabs: ElevenLabs API client
- ffmpeg-python: Video processing wrapper
- tenacity: Retry logic decorators

### System Dependencies
- FFmpeg: Video encoding and muxing

## Recent Changes

### 2024-11-17: Initial Implementation
- Complete end-to-end video generation pipeline
- Intelligent rate limiting for Gemini API
- Auto text snippet extraction
- 6 animation styles
- 9 voice options
- Real-time progress tracking
- Production-ready error handling

## API Requirements

This application requires valid API keys for:
1. **Google Gemini AI**: For image generation
2. **ElevenLabs**: For text-to-speech audio synthesis

Both APIs are paid services. Monitor your usage to control costs.

## Performance Notes

- Image generation is the slowest step (3-10 seconds per image with rate limiting)
- Audio generation is fast (typically 2-5 seconds for full script)
- Video assembly is quick (1-3 seconds)
- Total time depends on script length and rate limit settings
- Example: 10-sentence script with 3-second delay = ~2-3 minutes total

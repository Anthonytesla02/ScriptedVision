import streamlit as st
import os
import shutil
from pathlib import Path
from services.gemini_service import GeminiImageGenerator
from services.elevenlabs_service import ElevenLabsAudioGenerator
from services.frame_composer import FrameComposer
from utils.text_utils import split_script_into_sentences
from utils.video_utils import combine_frames_to_video, add_audio_to_video, cleanup_temp_files


st.set_page_config(
    page_title="AI Video Generator",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🎬 AI Video Generator")
st.markdown("Create professional animated videos from scripts using AI-powered image and audio generation.")

if 'video_generated' not in st.session_state:
    st.session_state.video_generated = False
    st.session_state.output_video_path = None


with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.subheader("🔑 API Keys")
    gemini_api_key = st.text_input(
        "Gemini API Key",
        type="password",
        help="Get your API key from https://ai.google.dev/"
    )
    
    elevenlabs_api_key = st.text_input(
        "ElevenLabs API Key",
        type="password",
        help="Get your API key from https://elevenlabs.io/"
    )
    
    st.divider()
    
    st.subheader("🎨 Animation Style")
    animation_styles = [
        "Minimal Sketch",
        "Doodle Style",
        "Watercolor",
        "Comic Style",
        "Line Art",
        "Abstract"
    ]
    selected_style = st.selectbox("Choose Style", animation_styles)
    
    st.divider()
    
    st.subheader("🔊 Voice Settings")
    voice_options = ["Rachel", "Adam", "Antoni", "Arnold", "Bella", "Domi", "Elli", "Josh", "Sam"]
    selected_voice = st.selectbox("Choose Voice", voice_options)
    
    st.divider()
    
    st.subheader("⚡ Advanced Settings")
    
    delay_between_calls = st.slider(
        "Delay Between API Calls (seconds)",
        min_value=1.0,
        max_value=10.0,
        value=3.0,
        step=0.5,
        help="Increase to avoid rate limits"
    )
    
    framerate = st.slider(
        "Frame Duration (seconds)",
        min_value=1,
        max_value=5,
        value=2,
        help="How long each frame appears"
    )
    
    output_fps = st.slider(
        "Output Video FPS",
        min_value=24,
        max_value=60,
        value=24,
        help="Frames per second for smooth playback"
    )


st.header("📝 Script Input")
script_input = st.text_area(
    "Enter your script",
    height=200,
    placeholder="Enter your script here. Each sentence will become one frame in the video...",
    help="The script will be automatically split into sentences. Each sentence generates one image frame."
)

col1, col2 = st.columns([1, 3])
with col1:
    generate_button = st.button("🎬 Generate Video", type="primary", use_container_width=True)
with col2:
    if st.session_state.video_generated and st.session_state.output_video_path:
        if os.path.exists(st.session_state.output_video_path):
            with open(st.session_state.output_video_path, 'rb') as f:
                st.download_button(
                    label="⬇️ Download Video",
                    data=f,
                    file_name="ai_generated_video.mp4",
                    mime="video/mp4",
                    use_container_width=True
                )


def generate_video():
    if not gemini_api_key or not elevenlabs_api_key:
        st.error("⚠️ Please provide both Gemini and ElevenLabs API keys in the sidebar.")
        return
    
    if not script_input or len(script_input.strip()) < 10:
        st.error("⚠️ Please enter a valid script (at least 10 characters).")
        return
    
    temp_dir = "temp_generation"
    output_dir = "outputs"
    os.makedirs(temp_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        progress_container = st.container()
        
        with progress_container:
            st.info("🚀 Starting video generation process...")
            
            sentences = split_script_into_sentences(script_input)
            total_sentences = len(sentences)
            
            st.success(f"✅ Script split into {total_sentences} sentences")
            
            st.divider()
            st.subheader("📊 Generation Progress")
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            gemini_generator = GeminiImageGenerator(
                api_key=gemini_api_key,
                delay_between_calls=delay_between_calls
            )
            
            frame_composer = FrameComposer()
            
            status_text.text("🎨 Generating images from Gemini...")
            
            for idx, sentence in enumerate(sentences):
                current_progress = (idx + 1) / (total_sentences * 3)
                progress_bar.progress(current_progress)
                status_text.text(f"🎨 Generating image {idx + 1}/{total_sentences}: {sentence[:50]}...")
                
                image_path = os.path.join(temp_dir, f"image_{idx:03d}.png")
                
                try:
                    gemini_generator.generate_image(
                        sentence=sentence,
                        style=selected_style,
                        output_path=image_path
                    )
                except Exception as e:
                    st.error(f"❌ Failed to generate image for sentence {idx + 1}: {str(e)}")
                    raise
            
            st.success(f"✅ All {total_sentences} images generated successfully!")
            
            status_text.text("🖼️ Composing frames...")
            
            for idx, sentence in enumerate(sentences):
                current_progress = (total_sentences + idx + 1) / (total_sentences * 3)
                progress_bar.progress(current_progress)
                status_text.text(f"🖼️ Composing frame {idx + 1}/{total_sentences}...")
                
                image_path = os.path.join(temp_dir, f"image_{idx:03d}.png")
                frame_path = os.path.join(temp_dir, f"frame_{idx:03d}.png")
                
                try:
                    frame_composer.create_frame(
                        image_path=image_path,
                        sentence=sentence,
                        frame_index=idx,
                        output_path=frame_path
                    )
                except Exception as e:
                    st.error(f"❌ Failed to compose frame {idx + 1}: {str(e)}")
                    raise
            
            st.success(f"✅ All {total_sentences} frames composed successfully!")
            
            status_text.text("🎤 Generating audio with ElevenLabs...")
            current_progress = (total_sentences * 2) / (total_sentences * 3)
            progress_bar.progress(current_progress)
            
            audio_path = os.path.join(temp_dir, "audio.mp3")
            elevenlabs_generator = ElevenLabsAudioGenerator(api_key=elevenlabs_api_key)
            
            try:
                elevenlabs_generator.generate_audio(
                    text=script_input,
                    output_path=audio_path,
                    voice=selected_voice
                )
                st.success("✅ Audio generated successfully!")
            except Exception as e:
                st.error(f"❌ Failed to generate audio: {str(e)}")
                raise
            
            status_text.text("🎥 Assembling video...")
            current_progress = 0.85
            progress_bar.progress(current_progress)
            
            video_without_audio = os.path.join(temp_dir, "video_no_audio.mp4")
            
            try:
                combine_frames_to_video(
                    frames_dir=temp_dir,
                    output_path=video_without_audio,
                    framerate=1/framerate,
                    fps=output_fps
                )
                st.success("✅ Video frames assembled!")
            except Exception as e:
                st.error(f"❌ Failed to assemble video: {str(e)}")
                raise
            
            status_text.text("🔊 Adding audio to video...")
            current_progress = 0.95
            progress_bar.progress(current_progress)
            
            final_video_path = os.path.join(output_dir, "final_video.mp4")
            
            try:
                add_audio_to_video(
                    video_path=video_without_audio,
                    audio_path=audio_path,
                    output_path=final_video_path
                )
                st.success("✅ Audio synchronized!")
            except Exception as e:
                st.error(f"❌ Failed to add audio: {str(e)}")
                raise
            
            progress_bar.progress(1.0)
            status_text.text("✅ Video generation complete!")
            
            st.session_state.video_generated = True
            st.session_state.output_video_path = final_video_path
            
            st.balloons()
            
            st.divider()
            st.success("🎉 Your video is ready!")
            
            st.video(final_video_path)
            
    except Exception as e:
        st.error(f"❌ An error occurred: {str(e)}")
        st.info("💡 Tip: Try increasing the 'Delay Between API Calls' in Advanced Settings to avoid rate limits.")
    
    finally:
        cleanup_temp_files(temp_dir)
        if os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except Exception:
                pass


if generate_button:
    generate_video()


st.divider()

with st.expander("ℹ️ How It Works"):
    st.markdown("""
    ### Video Generation Pipeline
    
    1. **Script Analysis**: Your script is automatically split into sentences using NLTK
    2. **Image Generation**: Each sentence is sent to Gemini to generate a unique illustration
    3. **Text Extraction**: Key words are automatically extracted from each sentence for overlay
    4. **Frame Composition**: Images and text are combined into 1080x1920 frames
    5. **Audio Synthesis**: ElevenLabs generates natural-sounding narration
    6. **Video Assembly**: FFmpeg combines frames and syncs audio
    
    ### Rate Limiting
    
    This app includes intelligent rate limiting to prevent API errors:
    - Configurable delays between API calls
    - Exponential backoff retry logic
    - Automatic request queuing
    
    If you encounter rate limit errors, increase the delay in Advanced Settings.
    """)

with st.expander("🎨 Animation Styles"):
    st.markdown("""
    - **Minimal Sketch**: Clean, simple white lines on black background
    - **Doodle Style**: Playful, hand-drawn chalk-like illustrations
    - **Watercolor**: Soft, flowing watercolor paintings
    - **Comic Style**: Bold, dynamic comic book illustrations
    - **Line Art**: Precise, architectural line drawings
    - **Abstract**: Geometric and flowing abstract shapes
    """)

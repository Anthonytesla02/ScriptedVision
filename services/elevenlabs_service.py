import os
from elevenlabs.client import ElevenLabs
from elevenlabs import save
from tenacity import retry, stop_after_attempt, wait_exponential


class ElevenLabsAudioGenerator:
    VOICE_NAME_TO_ID = {
        "Rachel": "21m00Tcm4TlvDq8ikWAM",
        "Adam": "pNInz6obpgDQGcFmaJgB",
        "Antoni": "ErXwobaYiN019PkySvjV",
        "Arnold": "VR6AewLTigWG4xSOukaG",
        "Bella": "EXAVITQu4vr4xnSDxMaL",
        "Domi": "AZnzlk1XvdvUeBnXmlld",
        "Elli": "MF3mGyEYCl7XYWbV9V6O",
        "Josh": "TxGEqnHWrfWFTfGW9XjX",
        "Sam": "yoZ06aMxZJJ28mfd3POQ"
    }
    
    def __init__(self, api_key: str):
        self.client = ElevenLabs(api_key=api_key)
        self.default_voice = "Rachel"
        self._voice_cache = None
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    def generate_audio(
        self,
        text: str,
        output_path: str = "audio.mp3",
        voice: str | None = None
    ) -> str:
        if voice is None:
            voice = self.default_voice
        
        voice_id = self.VOICE_NAME_TO_ID.get(voice, self.VOICE_NAME_TO_ID["Rachel"])
        
        try:
            audio_generator = self.client.text_to_speech.convert(
                text=text,
                voice_id=voice_id,
                model_id="eleven_monolingual_v1",
                output_format="mp3_44100_128"
            )
            
            save(audio_generator, output_path)
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Audio generation failed: {str(e)}")
    
    def get_available_voices(self):
        try:
            voices = self.client.voices.get_all()
            return [voice.name for voice in voices.voices]
        except Exception:
            return ["Rachel", "Adam", "Antoni", "Arnold", "Bella", "Domi", "Elli", "Josh", "Sam"]

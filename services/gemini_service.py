import os
import time
import base64
from typing import Optional
import google.generativeai as genai
from utils.rate_limiter import RateLimiter, retry_with_exponential_backoff


class GeminiImageGenerator:
    STYLE_PROMPTS = {
        "Minimal Sketch": "Minimal sketch-style illustration of: {sentence}. Simple white lines on pure black background, clean and minimal design.",
        "Doodle Style": "Hand-drawn doodle-style sketch representing: {sentence}. White chalk-like lines on black background, playful and informal.",
        "Watercolor": "Watercolor painting style illustration of: {sentence}. Soft, flowing watercolor art with gentle colors on dark background.",
        "Comic Style": "Comic book style illustration of: {sentence}. Bold lines, dynamic composition, black background with vibrant accents.",
        "Line Art": "Clean line art illustration of: {sentence}. Precise white lines on black background, architectural and precise.",
        "Abstract": "Abstract artistic interpretation of: {sentence}. White geometric and flowing shapes on black background."
    }
    
    def __init__(self, api_key: str, delay_between_calls: float = 3.0):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.rate_limiter = RateLimiter(delay_between_calls=delay_between_calls)
    
    @retry_with_exponential_backoff(max_attempts=5)
    def generate_image(
        self, 
        sentence: str, 
        style: str = "Minimal Sketch",
        output_path: str = "generated_image.png"
    ) -> str:
        self.rate_limiter.wait()
        
        prompt_template = self.STYLE_PROMPTS.get(style, self.STYLE_PROMPTS["Minimal Sketch"])
        prompt = prompt_template.format(sentence=sentence)
        
        prompt += "\n\nIMPORTANT: Do not include any text, words, or letters in the image. Only visual illustration."
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "response_modalities": ["image"],
                    "response_mime_type": "image/png"
                }
            )
            
            if response and hasattr(response, 'parts'):
                for part in response.parts:
                    if hasattr(part, 'inline_data'):
                        image_data = base64.b64decode(part.inline_data.data)
                        
                        with open(output_path, 'wb') as f:
                            f.write(image_data)
                        
                        return output_path
            
            raise Exception("No image generated in response")
            
        except Exception as e:
            raise Exception(f"Image generation failed: {str(e)}")
    
    def get_available_styles(self):
        return list(self.STYLE_PROMPTS.keys())

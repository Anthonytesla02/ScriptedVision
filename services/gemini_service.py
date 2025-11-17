import os
import time
from typing import Optional
from io import BytesIO
from google import genai
from google.genai import types
from utils.rate_limiter import RateLimiter, retry_with_exponential_backoff


class GeminiImageGenerator:
    STYLE_PROMPTS = {
        "Minimal Sketch": "Generate an image: Minimal sketch-style illustration of {sentence}. Simple white lines on pure black background, clean and minimal design.",
        "Doodle Style": "Generate an image: Hand-drawn doodle-style sketch representing {sentence}. White chalk-like lines on black background, playful and informal.",
        "Watercolor": "Generate an image: Watercolor painting style illustration of {sentence}. Soft, flowing watercolor art with gentle colors on dark background.",
        "Comic Style": "Generate an image: Comic book style illustration of {sentence}. Bold lines, dynamic composition, black background with vibrant accents.",
        "Line Art": "Generate an image: Clean line art illustration of {sentence}. Precise white lines on black background, architectural and precise.",
        "Abstract": "Generate an image: Abstract artistic interpretation of {sentence}. White geometric and flowing shapes on black background."
    }
    
    def __init__(self, api_key: str, delay_between_calls: float = 3.0):
        self.client = genai.Client(api_key=api_key)
        self.model = 'gemini-2.0-flash-exp'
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
        
        prompt += " Do not include any text, words, or letters in the image. Only visual illustration."
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_modalities=["Image"]
                )
            )
            
            if response and response.candidates and response.candidates[0].content.parts:  # type: ignore
                for part in response.candidates[0].content.parts:  # type: ignore
                    if part.inline_data and part.inline_data.data:
                        with open(output_path, 'wb') as f:
                            f.write(part.inline_data.data)
                        
                        return output_path
            
            raise Exception("No image generated in response")
            
        except Exception as e:
            raise Exception(f"Image generation failed: {str(e)}")
    
    def get_available_styles(self):
        return list(self.STYLE_PROMPTS.keys())

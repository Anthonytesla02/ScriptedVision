import os
from PIL import Image, ImageDraw, ImageFont
from typing import Tuple
from utils.text_utils import auto_extract_snippet


class FrameComposer:
    def __init__(
        self,
        canvas_size: Tuple[int, int] = (1080, 1920),
        font_size: int = 70,
        background_color: Tuple[int, int, int] = (0, 0, 0),
        text_color: Tuple[int, int, int] = (255, 255, 255)
    ):
        self.canvas_width, self.canvas_height = canvas_size
        self.font_size = font_size
        self.background_color = background_color
        self.text_color = text_color
        
        try:
            self.font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", self.font_size)
        except Exception:
            try:
                self.font = ImageFont.truetype("arial.ttf", self.font_size)
            except Exception:
                self.font = ImageFont.load_default()
    
    def create_frame(
        self,
        image_path: str,
        sentence: str,
        frame_index: int,
        output_path: str
    ) -> str:
        text_snippet = auto_extract_snippet(sentence)
        
        base = Image.new("RGB", (self.canvas_width, self.canvas_height), self.background_color)
        
        try:
            img = Image.open(image_path)
            img = img.resize((self.canvas_width // 2, self.canvas_height))
        except Exception as e:
            raise Exception(f"Failed to load image {image_path}: {str(e)}")
        
        if frame_index % 2 == 0:
            base.paste(img, (0, 0))
            text_x = self.canvas_width // 2 + 40
        else:
            base.paste(img, (self.canvas_width // 2, 0))
            text_x = 40
        
        draw = ImageDraw.Draw(base)
        
        max_width = self.canvas_width // 2 - 80
        wrapped_text = self._wrap_text(text_snippet, max_width)
        
        text_y = self.canvas_height // 3
        
        draw.multiline_text(
            (text_x, text_y),
            wrapped_text,
            fill=self.text_color,
            font=self.font,
            spacing=20
        )
        
        base.save(output_path)
        
        return output_path
    
    def _wrap_text(self, text: str, max_width: int) -> str:
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = self.font.getbbox(test_line)
            text_width = bbox[2] - bbox[0]
            
            if text_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return '\n'.join(lines)

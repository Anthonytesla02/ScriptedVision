import re
from typing import List
import nltk

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)
    nltk.download('punkt_tab', quiet=True)


def split_script_into_sentences(script: str) -> List[str]:
    sentences = nltk.sent_tokenize(script)
    return [s.strip() for s in sentences if s.strip()]


def auto_extract_snippet(sentence: str) -> str:
    first_part = sentence.split(',')[0].split(';')[0]
    
    filler_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 
        'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were',
        'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did'
    }
    
    words = [
        w for w in first_part.split() 
        if w.lower() not in filler_words and len(w) > 2
    ]
    
    snippet = ' '.join(words[:6])
    
    if len(snippet) < 3:
        snippet = ' '.join(sentence.split()[:4])
    
    return snippet.title()

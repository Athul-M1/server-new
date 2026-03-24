import re
from urllib.parse import urlparse
from app.config import Config

class SourceAnalyzer:
    """Analyzes source quality from URL"""
    
    def __init__(self):
        self.reliable_domains = set(Config.RELIABLE_DOMAINS)
        self.unreliable_domains = set(Config.UNRELIABLE_DOMAINS)
        
        self.suspicious_patterns = [
            r'\.(tk|ml|cf|ga|gq|xyz)$',  # Free domains
            r'wordpress\.com', 'blogspot\.com', 'weebly\.com',
            r'\.blog\.', '\.news\.', '\.truth\.'
        ]
        
        self.biased_indicators = [
            '-news', '-truth', '-exposed', '-real', '-facts',
            'daily', 'weekly', 'post', 'times'
        ]
    
    def analyze(self, url: str) -> int:
        """Analyze source quality (0-100)"""
        if not url or url.strip() == "":
            return 50  # Neutral if no URL
        
        try:
            # Extract domain
            parsed = urlparse(url if '://' in url else f'http://{url}')
            domain = parsed.netloc.lower()
            
            # Remove www prefix
            domain = domain.replace('www.', '')
            
            # Check against known lists
            if any(reliable in domain for reliable in self.reliable_domains):
                return 90  # High quality
            
            if any(unreliable in domain for unreliable in self.unreliable_domains):
                return 20  # Low quality
            
            # Check for suspicious patterns
            for pattern in self.suspicious_patterns:
                if re.search(pattern, domain):
                    return 35  # Suspicious
            
            # Check for biased indicators
            if any(indicator in domain for indicator in self.biased_indicators):
                return 40  # Possibly biased
            
            return 60  # Neutral/unknown
            
        except Exception:
            return 50  # Default on error

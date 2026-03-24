import re
from app.config import Config

class FakeNewsDetector:
    """Main detector class with rule-based analysis"""
    
    def __init__(self):
        # Rule-based patterns for fake news detection
        self.fake_indicators = [
            r'\b(?:breaking|shocking|unbelievable|secret|exposed|alert)\b',
            r'\b(?:won\'t believe|mind.?blowing|blow your mind|you won\'t believe)\b',
            r'\b(?:miracle.?cure|doctors.?hate|big.?pharma|hidden.?truth)\b',
            r'\b(?:they don\'t want you to know|government.?hiding)\b'
        ]
        
        self.reliable_domains = Config.RELIABLE_DOMAINS
        self.unreliable_domains = Config.UNRELIABLE_DOMAINS
    
    def extract_text_features(self, text: str) -> dict:
        """Extract features for rule-based analysis"""
        words = text.split()
        
        # More comprehensive features
        features = {
            'text_length': len(text),
            'word_count': len(words),
            'exclamation_count': text.count('!'),
            'question_count': text.count('?'),
            'ellipsis_count': text.count('...'),
            'caps_ratio': sum(1 for c in text[:200] if c.isupper()) / max(len(text[:200]), 1),
            'all_caps_words': sum(1 for word in words if len(word) > 2 and word.isupper()),
            'fake_pattern_count': 0,
            'has_url': 1 if 'http' in text.lower() else 0,
            'has_quotes': 1 if '"' in text or "'" in text else 0,
            'avg_word_length': sum(len(word) for word in words) / max(len(words), 1),
            'emotional_score': 0,
        } 
        # Check for fake news patterns
        text_lower = text.lower()
        
        # More comprehensive fake indicators
        fake_indicators = [
            # Sensational words
            r'\b(?:breaking|shocking|unbelievable|secret|exposed|alert|emergency)\b',
            # Clickbait phrases
            r'\b(?:won\'t believe|mind.?blowing|blow your mind|you won\'t believe|gone viral)\b',
            # Conspiracy words
            r'\b(?:miracle.?cure|doctors.?hate|big.?pharma|hidden.?truth|cover.?up)\b',
            # Authority challenging & Biased rhetoric
            r'\b(?:they don\'t want you to know|government.?hiding|mainstream media|silent|censored|fake.?news|dishonest|enemies|haters)\b',
            # Urgency words
            r'\b(?:urgent|warning|danger|critical|important|must.?read|must.?see)\b',
            # Exaggeration
            r'\b(?:amazing|incredible|unbelievable|astounding|stunning|jaw.?dropping|sensational)\b'
        ]
        
        for pattern in fake_indicators:
            matches = re.findall(pattern, text_lower)
            features['fake_pattern_count'] += len(matches)
        
        # Emotional words
        emotional_words = ['shocking', 'amazing', 'horrifying', 'unbelievable',
                          'astonishing', 'stunning', 'outrageous', 'disgusting',
                          'terrifying', 'furious', 'angry', 'happy', 'sad']
        features['emotional_score'] = sum(1 for word in emotional_words if word in text_lower)
        
        return features

    def _is_gibberish(self, text: str) -> bool:
        """Heuristic to detect keyboard mashes or gibberish"""
        if not text: return True
        
        # 1. Word length check (news rarely has words > 30 chars)
        words = text.split()
        if any(len(word) > 35 for word in words):
            return True
        
        # 2. Consonant cluster check (e.g., "hgrhhdshfg")
        if re.search(r'[^aeiouy\s]{7,}', text.lower()):
            return True
            
        # 3. Repeating characters
        if re.search(r'(.)\1{4,}', text):
            return True
            
        return False

    def calculate_rule_score(self, features: dict) -> float:
        """Calculate fake probability based on rules (0-100)"""
        score = 0
        text = features.get('raw_text', '')
        
        # EXTREME PRIORITY: Gibberish/Mashed strings
        if self._is_gibberish(text):
            return 99.0
            
        # 1. Exclamation marks (refined)
        if features['exclamation_count'] > 0:
            if features['exclamation_count'] > 2:
                score += min(45, 15 + (features['exclamation_count'] - 2) * 12)
            else:
                score += 10
        
        # 2. ALL CAPS words
        if features['all_caps_words'] > 1:
            score += min(40, 10 + features['all_caps_words'] * 8)
        
        # 3. Fake pattern counts (CRITICAL)
        if features['fake_pattern_count'] > 0:
            score += min(85, 35 + features['fake_pattern_count'] * 30)
        
        # 4. Caps ratio
        if features['caps_ratio'] > 0.25:
            score += min(40, 15 + (features['caps_ratio'] - 0.2) * 150)
        
        # 5. Emotional words
        if features['emotional_score'] > 1:
            score += min(30, 10 + features['emotional_score'] * 10)
        
        # 6. Ellipsis
        if features['ellipsis_count'] > 0:
            score += 20
        
        # 7. Multiple question marks
        if features['question_count'] > 1:
            score += min(25, features['question_count'] * 10)
        
        # Base suspicious characteristics boost
        if features['fake_pattern_count'] > 0:
            score += 20
            
        return min(99, score)

from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class NarrationEngine:
    """
    Narration Engine for processing and managing different narration styles
    """
    
    def __init__(self):
        self.tone_profiles = {
            "Professional": {
                "speed": 1.0,
                "pitch_variation": 0.3,
                "pause_frequency": 0.5,
                "formality": 0.9
            },
            "Casual": {
                "speed": 1.1,
                "pitch_variation": 0.6,
                "pause_frequency": 0.3,
                "formality": 0.3
            },
            "Dramatic": {
                "speed": 0.9,
                "pitch_variation": 0.8,
                "pause_frequency": 0.7,
                "formality": 0.6
            },
            "Cheerful": {
                "speed": 1.2,
                "pitch_variation": 0.7,
                "pause_frequency": 0.2,
                "formality": 0.4
            },
            "Serious": {
                "speed": 0.8,
                "pitch_variation": 0.2,
                "pause_frequency": 0.6,
                "formality": 0.8
            },
            "Mysterious": {
                "speed": 0.7,
                "pitch_variation": 0.5,
                "pause_frequency": 0.8,
                "formality": 0.7
            },
            "Energetic": {
                "speed": 1.3,
                "pitch_variation": 0.8,
                "pause_frequency": 0.1,
                "formality": 0.2
            },
            "Calm": {
                "speed": 0.9,
                "pitch_variation": 0.3,
                "pause_frequency": 0.4,
                "formality": 0.5
            }
        }
        
        self.voice_profiles = {
            "Male Deep": {
                "base_pitch": 0.2,
                "resonance": 0.8,
                "breathiness": 0.3
            },
            "Female Warm": {
                "base_pitch": 0.7,
                "resonance": 0.6,
                "breathiness": 0.4
            },
            "Male Young": {
                "base_pitch": 0.5,
                "resonance": 0.5,
                "breathiness": 0.2
            },
            "Female Professional": {
                "base_pitch": 0.6,
                "resonance": 0.7,
                "breathiness": 0.2
            },
            "Neutral": {
                "base_pitch": 0.5,
                "resonance": 0.5,
                "breathiness": 0.3
            },
            "Child-like": {
                "base_pitch": 0.9,
                "resonance": 0.3,
                "breathiness": 0.1
            },
            "Elderly": {
                "base_pitch": 0.3,
                "resonance": 0.4,
                "breathiness": 0.6
            },
            "Robotic": {
                "base_pitch": 0.5,
                "resonance": 0.2,
                "breathiness": 0.0
            }
        }
    
    def get_tone_profile(self, tone: str) -> Dict[str, float]:
        """Get tone profile parameters"""
        return self.tone_profiles.get(tone, self.tone_profiles["Professional"])
    
    def get_voice_profile(self, voice: str) -> Dict[str, float]:
        """Get voice profile parameters"""
        return self.voice_profiles.get(voice, self.voice_profiles["Neutral"])
    
    def analyze_text_complexity(self, text: str) -> Dict[str, Any]:
        """Analyze text complexity for narration optimization"""
        words = text.split()
        sentences = text.split('.')
        
        return {
            "word_count": len(words),
            "sentence_count": len(sentences),
            "avg_word_length": sum(len(word) for word in words) / len(words) if words else 0,
            "avg_sentence_length": len(words) / len(sentences) if sentences else 0,
            "complexity_score": self._calculate_complexity_score(text)
        }
    
    def _calculate_complexity_score(self, text: str) -> float:
        """Calculate text complexity score (0.0 - 1.0)"""
        words = text.split()
        if not words:
            return 0.0
        
        # Simple complexity metrics
        long_words = sum(1 for word in words if len(word) > 6)
        long_word_ratio = long_words / len(words)
        
        # Punctuation complexity
        complex_punctuation = text.count(';') + text.count(':') + text.count('—')
        punctuation_score = min(complex_punctuation / 10, 1.0)
        
        # Overall complexity
        complexity = (long_word_ratio * 0.7) + (punctuation_score * 0.3)
        return min(complexity, 1.0)
    
    def suggest_optimal_settings(self, text: str) -> Dict[str, Any]:
        """Suggest optimal narration settings based on text analysis"""
        analysis = self.analyze_text_complexity(text)
        
        # Adjust creativity based on complexity
        if analysis["complexity_score"] > 0.7:
            creativity_suggestion = 0.3  # Lower creativity for complex text
        elif analysis["complexity_score"] < 0.3:
            creativity_suggestion = 0.8  # Higher creativity for simple text
        else:
            creativity_suggestion = 0.5
        
        # Adjust emphasis based on sentence length
        if analysis["avg_sentence_length"] > 15:
            emphasis_suggestion = 0.7  # More emphasis for long sentences
        else:
            emphasis_suggestion = 0.4
        
        return {
            "recommended_creativity": creativity_suggestion,
            "recommended_emphasis": emphasis_suggestion,
            "text_analysis": analysis,
            "reasoning": self._generate_reasoning(analysis, creativity_suggestion, emphasis_suggestion)
        }
    
    def _generate_reasoning(self, analysis: Dict, creativity: float, emphasis: float) -> str:
        """Generate reasoning for suggestions"""
        reasons = []
        
        if analysis["complexity_score"] > 0.7:
            reasons.append("High text complexity suggests lower creativity for clarity")
        elif analysis["complexity_score"] < 0.3:
            reasons.append("Simple text allows for higher creative interpretation")
        
        if analysis["avg_sentence_length"] > 15:
            reasons.append("Long sentences benefit from stronger emphasis")
        elif analysis["avg_sentence_length"] < 8:
            reasons.append("Short sentences work well with moderate emphasis")
        
        return "; ".join(reasons) if reasons else "Standard settings recommended"

import requests
import json
import base64
import io
import wave
import numpy as np
from typing import Dict, Any, Optional
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IBMGraniteClient:
    """
    IBM Granite Model Client for Narration Generation
    
    This client integrates with IBM's Granite model to generate enhanced narrations
    with configurable creativity and emphasis parameters.
    """
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        Initialize the IBM Granite client
        
        Args:
            api_key: IBM Cloud API key (can be set via environment variable IBM_GRANITE_API_KEY)
            base_url: Base URL for IBM Granite API (can be set via environment variable IBM_GRANITE_BASE_URL)
        """
        self.api_key = api_key or os.getenv('IBM_GRANITE_API_KEY')
        self.base_url = base_url or os.getenv('IBM_GRANITE_BASE_URL', 'https://us-south.ml.cloud.ibm.com')
        
        # Default model configuration
        self.model_id = "ibm/granite-13b-instruct-v2"
        self.project_id = os.getenv('IBM_GRANITE_PROJECT_ID')
        
        # Initialize session
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {self._get_access_token()}',
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            })
    
    def _get_access_token(self) -> str:
        """
        Get IBM Cloud access token using API key
        
        Returns:
            Access token string
        """
        if not self.api_key:
            logger.warning("No API key provided. Using mock mode.")
            return "mock_token"
        
        try:
            token_url = "https://iam.cloud.ibm.com/identity/token"
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json'
            }
            data = {
                'grant_type': 'urn:iam:params:oauth:grant-type:apikey',
                'apikey': self.api_key
            }
            
            response = requests.post(token_url, headers=headers, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            return token_data['access_token']
            
        except Exception as e:
            logger.error(f"Error getting access token: {str(e)}")
            return "mock_token"
    
    def generate_narration(self, 
                          text: str, 
                          tone: str, 
                          voice: str, 
                          creativity_level: float = 0.7, 
                          emphasis_strength: float = 0.5) -> Dict[str, Any]:
        """
        Generate narration using IBM Granite model with two key parameters
        
        Args:
            text: Input text to narrate
            tone: Desired tone (Professional, Casual, Dramatic, etc.)
            voice: Desired voice type (Male Deep, Female Warm, etc.)
            creativity_level: Controls creativity in narration style (0.0-1.0)
            emphasis_strength: Controls emphasis on key words (0.0-1.0)
        
        Returns:
            Dictionary containing generated audio data, enhanced text, and metadata
        """
        try:
            # Step 1: Generate enhanced text using Granite model
            enhanced_text = self._generate_enhanced_text(
                text, tone, voice, creativity_level, emphasis_strength
            )
            
            # Step 2: Convert enhanced text to audio
            audio_data = self._text_to_speech(enhanced_text, voice, emphasis_strength)
            
            # Step 3: Calculate duration
            duration = self._calculate_audio_duration(audio_data)
            
            return {
                'enhanced_text': enhanced_text,
                'audio_data': audio_data,
                'duration': duration,
                'parameters': {
                    'creativity_level': creativity_level,
                    'emphasis_strength': emphasis_strength,
                    'tone': tone,
                    'voice': voice
                },
                'model_info': {
                    'model_id': self.model_id,
                    'timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating narration: {str(e)}")
            # Return mock data for development/testing
            return self._generate_mock_narration(text, tone, voice, creativity_level, emphasis_strength)
    
    def _generate_enhanced_text(self, 
                               text: str, 
                               tone: str, 
                               voice: str, 
                               creativity_level: float, 
                               emphasis_strength: float) -> str:
        """
        Use IBM Granite model to enhance text for narration
        
        The two key parameters are used as follows:
        - creativity_level: Controls how creatively the model interprets and enhances the text
        - emphasis_strength: Influences how the model marks emphasis and intonation
        """
        
        # Construct prompt for Granite model
        prompt = self._build_granite_prompt(text, tone, voice, creativity_level, emphasis_strength)
        
        # Prepare request payload
        payload = {
            "model_id": self.model_id,
            "input": prompt,
            "parameters": {
                "decoding_method": "greedy" if creativity_level < 0.5 else "sample",
                "temperature": creativity_level,  # First parameter: creativity
                "top_p": 0.9,
                "top_k": 50,
                "max_new_tokens": 1000,
                "repetition_penalty": 1.1,
                "stop_sequences": ["</enhanced_text>"]
            },
            "project_id": self.project_id
        }
        
        if not self.api_key or self.api_key == "mock_token":
            # Return mock enhanced text for development
            return self._generate_mock_enhanced_text(text, tone, voice, creativity_level, emphasis_strength)
        
        try:
            # Make API call to IBM Granite
            url = f"{self.base_url}/ml/v1-beta/generation/text"
            response = self.session.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            generated_text = result['results'][0]['generated_text']
            
            # Extract enhanced text from response
            enhanced_text = self._extract_enhanced_text(generated_text)
            return enhanced_text
            
        except Exception as e:
            logger.error(f"Error calling Granite API: {str(e)}")
            return self._generate_mock_enhanced_text(text, tone, voice, creativity_level, emphasis_strength)
    
    def _build_granite_prompt(self, 
                             text: str, 
                             tone: str, 
                             voice: str, 
                             creativity_level: float, 
                             emphasis_strength: float) -> str:
        """
        Build a structured prompt for IBM Granite model
        """
        emphasis_instructions = {
            0.0: "minimal emphasis, very flat delivery",
            0.3: "subtle emphasis on key words",
            0.5: "moderate emphasis and natural intonation",
            0.7: "strong emphasis on important concepts",
            1.0: "dramatic emphasis with significant vocal variation"
        }
        
        # Find closest emphasis instruction
        emphasis_key = min(emphasis_instructions.keys(), key=lambda x: abs(x - emphasis_strength))
        emphasis_instruction = emphasis_instructions[emphasis_key]
        
        prompt = f"""
You are an expert narration script writer. Your task is to enhance the following text for {tone.lower()} narration with a {voice.lower()} voice.

CREATIVITY LEVEL: {creativity_level} (0.0 = conservative, 1.0 = highly creative)
EMPHASIS STRENGTH: {emphasis_strength} ({emphasis_instruction})

Original Text:
{text}

Instructions:
1. Enhance the text to match the {tone} tone
2. Add natural pauses, emphasis markers, and vocal cues appropriate for {voice}
3. Use creativity level {creativity_level} to determine how much to modify the original text
4. Apply emphasis strength {emphasis_strength} to determine vocal emphasis patterns
5. Maintain the core message while improving delivery

Enhanced Text for Narration:
<enhanced_text>
"""
        return prompt
    
    def _extract_enhanced_text(self, generated_text: str) -> str:
        """Extract the enhanced text from Granite model response"""
        # Look for text between markers or return the generated text
        if "<enhanced_text>" in generated_text:
            start = generated_text.find("<enhanced_text>") + len("<enhanced_text>")
            end = generated_text.find("</enhanced_text>")
            if end != -1:
                return generated_text[start:end].strip()
        
        return generated_text.strip()
    
    def _text_to_speech(self, text: str, voice: str, emphasis_strength: float) -> bytes:
        """
        Convert enhanced text to speech audio
        
        In a real implementation, this would use IBM Watson Text-to-Speech
        or another TTS service. For now, we'll generate mock audio data.
        """
        # Mock audio generation for development
        return self._generate_mock_audio(text, voice, emphasis_strength)
    
    def _generate_mock_audio(self, text: str, voice: str, emphasis_strength: float) -> bytes:
        """
        Generate mock audio data for development/testing
        """
        # Create a simple sine wave as mock audio
        duration = len(text) * 0.1  # Rough estimate: 0.1 seconds per character
        sample_rate = 44100
        frequency = 440  # A4 note
        
        # Adjust frequency based on voice type
        voice_frequencies = {
            "Male Deep": 220,
            "Female Warm": 330,
            "Male Young": 294,
            "Female Professional": 349,
            "Neutral": 261,
            "Child-like": 523,
            "Elderly": 196,
            "Robotic": 440
        }
        
        frequency = voice_frequencies.get(voice, 440)
        
        # Generate sine wave
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Apply emphasis strength to amplitude variation
        base_amplitude = 0.3
        amplitude_variation = emphasis_strength * 0.4
        amplitude = base_amplitude + amplitude_variation * np.sin(2 * np.pi * 0.5 * t)
        
        wave_data = amplitude * np.sin(2 * np.pi * frequency * t)
        
        # Convert to 16-bit PCM
        wave_data = (wave_data * 32767).astype(np.int16)
        
        # Create WAV file in memory
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(wave_data.tobytes())
        
        return buffer.getvalue()
    
    def _calculate_audio_duration(self, audio_data: bytes) -> float:
        """Calculate duration of audio data in seconds"""
        try:
            buffer = io.BytesIO(audio_data)
            with wave.open(buffer, 'rb') as wav_file:
                frames = wav_file.getnframes()
                sample_rate = wav_file.getframerate()
                duration = frames / sample_rate
                return duration
        except Exception as e:
            logger.error(f"Error calculating audio duration: {str(e)}")
            return 0.0
    
    def _generate_mock_enhanced_text(self, 
                                   text: str, 
                                   tone: str, 
                                   voice: str, 
                                   creativity_level: float, 
                                   emphasis_strength: float) -> str:
        """
        Generate mock enhanced text for development/testing
        """
        # Apply basic enhancements based on parameters
        enhanced = text
        
        # Apply creativity modifications
        if creativity_level > 0.7:
            enhanced = f"[Creative interpretation] {enhanced}"
        elif creativity_level > 0.4:
            enhanced = f"[Enhanced delivery] {enhanced}"
        
        # Apply emphasis markers based on emphasis strength
        if emphasis_strength > 0.7:
            # Add strong emphasis markers
            words = enhanced.split()
            for i, word in enumerate(words):
                if len(word) > 6 and i % 4 == 0:  # Emphasize longer words periodically
                    words[i] = f"**{word}**"
            enhanced = " ".join(words)
        elif emphasis_strength > 0.4:
            # Add moderate emphasis
            enhanced = enhanced.replace(".", ". [pause]")
            enhanced = enhanced.replace("!", "! [emphasis]")
        
        # Add tone-specific modifications
        tone_prefixes = {
            "Professional": "[Professional tone]",
            "Casual": "[Relaxed delivery]",
            "Dramatic": "[Dramatic emphasis]",
            "Cheerful": "[Upbeat tone]",
            "Serious": "[Serious tone]",
            "Mysterious": "[Mysterious whisper]",
            "Energetic": "[High energy]",
            "Calm": "[Calm, soothing]"
        }
        
        prefix = tone_prefixes.get(tone, "[Enhanced]")
        enhanced = f"{prefix} {enhanced}"
        
        return enhanced
    
    def _generate_mock_narration(self, 
                               text: str, 
                               tone: str, 
                               voice: str, 
                               creativity_level: float, 
                               emphasis_strength: float) -> Dict[str, Any]:
        """
        Generate complete mock narration data for development/testing
        """
        enhanced_text = self._generate_mock_enhanced_text(text, tone, voice, creativity_level, emphasis_strength)
        audio_data = self._generate_mock_audio(enhanced_text, voice, emphasis_strength)
        duration = self._calculate_audio_duration(audio_data)
        
        return {
            'enhanced_text': enhanced_text,
            'audio_data': audio_data,
            'duration': duration,
            'parameters': {
                'creativity_level': creativity_level,
                'emphasis_strength': emphasis_strength,
                'tone': tone,
                'voice': voice
            },
            'model_info': {
                'model_id': f"mock_{self.model_id}",
                'timestamp': datetime.now().isoformat(),
                'mode': 'development'
            }
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test connection to IBM Granite API
        
        Returns:
            Dictionary with connection status and details
        """
        if not self.api_key:
            return {
                'status': 'mock_mode',
                'message': 'No API key provided. Running in mock mode.',
                'api_key_present': False
            }
        
        try:
            # Test token generation
            token = self._get_access_token()
            
            if token == "mock_token":
                return {
                    'status': 'mock_mode',
                    'message': 'API key present but connection failed. Running in mock mode.',
                    'api_key_present': True
                }
            
            # Test API endpoint
            url = f"{self.base_url}/ml/v1-beta/generation/text"
            test_payload = {
                "model_id": self.model_id,
                "input": "Test connection",
                "parameters": {"max_new_tokens": 10},
                "project_id": self.project_id
            }
            
            response = self.session.post(url, json=test_payload)
            
            if response.status_code == 200:
                return {
                    'status': 'connected',
                    'message': 'Successfully connected to IBM Granite API',
                    'api_key_present': True,
                    'model_id': self.model_id
                }
            else:
                return {
                    'status': 'error',
                    'message': f'API returned status code: {response.status_code}',
                    'api_key_present': True
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Connection test failed: {str(e)}',
                'api_key_present': bool(self.api_key)
            }

import io
import wave
import numpy as np
from typing import Dict, Any, Optional
import base64
import logging

logger = logging.getLogger(__name__)

class AudioUtils:
    """
    Audio utilities for processing and manipulating audio data
    """
    
    def __init__(self):
        self.sample_rate = 44100
        self.channels = 1  # Mono
        self.sample_width = 2  # 16-bit
    
    def validate_audio_data(self, audio_data: bytes) -> bool:
        """Validate if audio data is a valid WAV file"""
        try:
            buffer = io.BytesIO(audio_data)
            with wave.open(buffer, 'rb') as wav_file:
                # Check if it's a valid WAV file
                return wav_file.getnframes() > 0
        except Exception as e:
            logger.error(f"Audio validation failed: {str(e)}")
            return False
    
    def get_audio_info(self, audio_data: bytes) -> Dict[str, Any]:
        """Get information about audio data"""
        try:
            buffer = io.BytesIO(audio_data)
            with wave.open(buffer, 'rb') as wav_file:
                return {
                    'channels': wav_file.getnchannels(),
                    'sample_width': wav_file.getsampwidth(),
                    'sample_rate': wav_file.getframerate(),
                    'frames': wav_file.getnframes(),
                    'duration': wav_file.getnframes() / wav_file.getframerate(),
                    'size_bytes': len(audio_data)
                }
        except Exception as e:
            logger.error(f"Error getting audio info: {str(e)}")
            return {}
    
    def convert_to_base64(self, audio_data: bytes) -> str:
        """Convert audio data to base64 string"""
        return base64.b64encode(audio_data).decode('utf-8')
    
    def convert_from_base64(self, base64_data: str) -> bytes:
        """Convert base64 string to audio data"""
        return base64.b64decode(base64_data)
    
    def normalize_audio(self, audio_data: bytes, target_level: float = 0.8) -> bytes:
        """Normalize audio to target level"""
        try:
            buffer = io.BytesIO(audio_data)
            with wave.open(buffer, 'rb') as wav_file:
                frames = wav_file.readframes(wav_file.getnframes())
                audio_array = np.frombuffer(frames, dtype=np.int16)
            
            # Normalize
            max_val = np.max(np.abs(audio_array))
            if max_val > 0:
                normalized = audio_array * (target_level * 32767 / max_val)
                normalized = np.clip(normalized, -32767, 32767).astype(np.int16)
            else:
                normalized = audio_array
            
            # Create new WAV file
            output_buffer = io.BytesIO()
            with wave.open(output_buffer, 'wb') as output_wav:
                output_wav.setnchannels(1)
                output_wav.setsampwidth(2)
                output_wav.setframerate(self.sample_rate)
                output_wav.writeframes(normalized.tobytes())
            
            return output_buffer.getvalue()
            
        except Exception as e:
            logger.error(f"Error normalizing audio: {str(e)}")
            return audio_data
    
    def adjust_volume(self, audio_data: bytes, volume_factor: float) -> bytes:
        """Adjust audio volume by factor (1.0 = no change, 0.5 = half volume, 2.0 = double volume)"""
        try:
            buffer = io.BytesIO(audio_data)
            with wave.open(buffer, 'rb') as wav_file:
                frames = wav_file.readframes(wav_file.getnframes())
                audio_array = np.frombuffer(frames, dtype=np.int16)
            
            # Adjust volume
            adjusted = audio_array * volume_factor
            adjusted = np.clip(adjusted, -32767, 32767).astype(np.int16)
            
            # Create new WAV file
            output_buffer = io.BytesIO()
            with wave.open(output_buffer, 'wb') as output_wav:
                output_wav.setnchannels(1)
                output_wav.setsampwidth(2)
                output_wav.setframerate(self.sample_rate)
                output_wav.writeframes(adjusted.tobytes())
            
            return output_buffer.getvalue()
            
        except Exception as e:
            logger.error(f"Error adjusting volume: {str(e)}")
            return audio_data
    
    def create_silence(self, duration_seconds: float) -> bytes:
        """Create silent audio of specified duration"""
        frames = int(self.sample_rate * duration_seconds)
        silence = np.zeros(frames, dtype=np.int16)
        
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wav_file:
            wav_file.setnchannels(self.channels)
            wav_file.setsampwidth(self.sample_width)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(silence.tobytes())
        
        return buffer.getvalue()
    
    def concatenate_audio(self, audio_list: list) -> bytes:
        """Concatenate multiple audio files"""
        if not audio_list:
            return self.create_silence(0.1)
        
        try:
            combined_audio = []
            
            for audio_data in audio_list:
                buffer = io.BytesIO(audio_data)
                with wave.open(buffer, 'rb') as wav_file:
                    frames = wav_file.readframes(wav_file.getnframes())
                    audio_array = np.frombuffer(frames, dtype=np.int16)
                    combined_audio.extend(audio_array)
            
            # Convert back to bytes
            combined_array = np.array(combined_audio, dtype=np.int16)
            
            output_buffer = io.BytesIO()
            with wave.open(output_buffer, 'wb') as output_wav:
                output_wav.setnchannels(self.channels)
                output_wav.setsampwidth(self.sample_width)
                output_wav.setframerate(self.sample_rate)
                output_wav.writeframes(combined_array.tobytes())
            
            return output_buffer.getvalue()
            
        except Exception as e:
            logger.error(f"Error concatenating audio: {str(e)}")
            return audio_list[0] if audio_list else self.create_silence(0.1)

"""
Text-to-Speech Module
Converts text to spoken audio using pyttsx3 (offline TTS engine).
"""

import pyttsx3
from typing import Optional


class TextToSpeech:
    def __init__(self):
        self.engine: Optional[pyttsx3.Engine] = None
        self._initialized = False
        self._rate = 150  # Words per minute
        self._volume = 0.9  # 0.0 to 1.0
        self._voice_id: Optional[str] = None

    def initialize(self) -> bool:
        """Initialize the TTS engine."""
        try:
            self.engine = pyttsx3.init('sapi5')  # SAPI5 on Windows
            self._configure_engine()
            self._initialized = True
            return True
        except Exception as e:
            print(f"Error initializing TTS engine: {e}")
            return False

    def _configure_engine(self):
        """Configure engine properties."""
        if self.engine is None:
            return

        # Set speech rate
        self.engine.setProperty('rate', self._rate)

        # Set volume
        self.engine.setProperty('volume', self._volume)

        # Try to get a female voice (usually sounds more natural)
        voices = self.engine.getProperty('voices')
        if voices:
            # Prefer female voice if available (often index 1)
            if self._voice_id is None:
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self._voice_id = voice.id
                        break
                if self._voice_id is None and voices:
                    self._voice_id = voices[0].id
            self.engine.setProperty('voice', self._voice_id)

    def speak(self, text: str, block: bool = True):
        """
        Speak the given text.

        Args:
            text: Text to speak
            block: If True, wait until speech is complete
        """
        if not self._initialized:
            if not self.initialize():
                return

        if self.engine is None:
            return

        print(f"Speaking: {text}")
        self.engine.say(text)
        if block:
            self.engine.runAndWait()
        else:
            self.engine.startLoop(False)

    def speak_async(self, text: str):
        """Speak text asynchronously (non-blocking)."""
        self.speak(text, block=False)

    def stop(self):
        """Stop current speech."""
        if self.engine:
            self.engine.stop()

    def set_rate(self, rate: int):
        """Set speech rate (words per minute)."""
        self._rate = rate
        if self.engine:
            self.engine.setProperty('rate', rate)

    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)."""
        self._volume = max(0.0, min(1.0, volume))
        if self.engine:
            self.engine.setProperty('volume', self._volume)

    def list_voices(self) -> list:
        """List available voices."""
        if not self._initialized:
            self.initialize()
        if self.engine:
            return self.engine.getProperty('voices')
        return []

    def get_default_response(self) -> str:
        """Get a default acknowledgment phrase."""
        import random
        responses = [
            "Yes, I'm listening.",
            "Sure, I can help with that.",
            "Okay, processing your request.",
            "I'm on it.",
            "Absolutely."
        ]
        return random.choice(responses)

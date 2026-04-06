"""
Speech Recognition Module
Handles microphone input and converts speech to text.
"""

import speech_recognition as sr
from typing import Optional, Callable


class SpeechRecognizer:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self._adjust_for_ambient_noise = True

    def initialize_microphone(self) -> bool:
        """Initialize the microphone and adjust for ambient noise."""
        try:
            self.microphone = sr.Microphone()
            if self._adjust_for_ambient_noise:
                print("Calibrating for ambient noise... Please wait.")
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("Calibration complete.")
            return True
        except Exception as e:
            print(f"Error initializing microphone: {e}")
            return False

    def listen(self, timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
        """
        Listen for speech and convert it to text.

        Args:
            timeout: Seconds to wait for speech to start
            phrase_time_limit: Maximum seconds for the phrase

        Returns:
            Recognized text or None if recognition failed
        """
        if self.microphone is None:
            if not self.initialize_microphone():
                return None

        try:
            with self.microphone as source:
                print("Listening...")
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

            return self.recognize_audio(audio)
        except sr.WaitTimeoutError:
            print("No speech detected within timeout.")
            return None
        except Exception as e:
            print(f"Error during listening: {e}")
            return None

    def recognize_audio(self, audio: sr.AudioData) -> Optional[str]:
        """
        Recognize speech from audio data using Google's free API.

        Args:
            audio: AudioData object from speech_recognition

        Returns:
            Recognized text or None if recognition failed
        """
        try:
            # Try Google Speech Recognition (free, no API key needed)
            text = self.recognizer.recognize_google(audio)
            print(f"Recognized: {text}")
            return text
        except sr.UnknownValueError:
            print("Could not understand audio.")
            return None
        except sr.RequestError as e:
            print(f"Speech recognition service error: {e}")
            return None

    def listen_for_wake_word(self, wake_word: str = "hey assistant") -> bool:
        """
        Listen specifically for a wake word.

        Args:
            wake_word: The phrase to listen for

        Returns:
            True if wake word was detected
        """
        text = self.listen(timeout=3, phrase_time_limit=2)
        if text and wake_word.lower() in text.lower():
            return True
        return False

    def start_listening(self, callback: Callable[[str], None]):
        """
        Continuously listen and call callback with recognized text.

        Args:
            callback: Function to call with recognized text
        """
        if self.microphone is None:
            if not self.initialize_microphone():
                return

        print("Starting continuous listening mode...")
        while True:
            text = self.listen()
            if text:
                callback(text)

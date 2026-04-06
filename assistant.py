"""
Advanced Voice Assistant for Windows
A comprehensive AI-powered voice-controlled assistant with conversational memory,
multi-step workflows, productivity features, and cross-app integration.
"""

import os
import time
import threading
import json
import webbrowser
from datetime import datetime
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


from speech_recognizer import SpeechRecognizer
from text_to_speech import TextToSpeech
from ai_engine import AIEngine, ConversationMemory, StructuredAction
from workflow_executor import WorkflowExecutor, Workflow
from productivity import ProductivityManager
from app_integrations import IntegrationManager
from web_integration import WebIntegration
from command_processor import CommandProcessor


class AdvancedVoiceAssistant:
    """
    Advanced Voice Assistant with AI capabilities.

    Features:
    - Natural language understanding with intent recognition
    - Conversational memory and context awareness
    - Multi-step workflow execution
    - Productivity management (reminders, todos, notes, alarms)
    - Cross-app integration (WhatsApp, Spotify, Gmail, YouTube, etc.)
    - Structured action generation
    """

    def __init__(self, wake_word_enabled: bool = False, data_dir: str = None):
        """
        Initialize the Advanced Voice Assistant.

        Args:
            wake_word_enabled: If True, require wake word before commands
            data_dir: Directory for storing user data and preferences
        """
        print("Initializing Advanced Voice Assistant...")

        # Core components
        self.tts = TextToSpeech()
        self.speech = SpeechRecognizer()
        self.web = WebIntegration()

        # AI and memory
        self.memory = ConversationMemory()
        self.ai = AIEngine(memory=self.memory)

        # Executors and managers
        self.workflow_executor = WorkflowExecutor(tts=self.tts)
        self.productivity = ProductivityManager(
            data_dir=data_dir,
            on_reminder_callback=self._on_reminder
        )
        self.integrations = IntegrationManager()
        self.processor = CommandProcessor(self.tts)

        # State
        self.wake_word_enabled = wake_word_enabled
        self.wake_word = "hey assistant"
        self.running = False
        self.paused = False
        self.confirmation_pending: Optional[StructuredAction] = None

        # Initialize components
        self._initialize()

    def _initialize(self):
        """Initialize all components."""
        # Initialize TTS
        if self.tts.initialize():
            print("  Text-to-Speech: Ready")
        else:
            print("  Text-to-Speech: Failed")

        # Initialize microphone
        if self.speech.initialize_microphone():
            print("  Speech Recognition: Ready")
        else:
            print("  Speech Recognition: Failed")

        # Load user preferences
        self._load_preferences()

    def _load_preferences(self):
        """Load user preferences from memory."""
        # Check for saved preferences
        saved_wake_word = self.memory.get_preference('wake_word')
        if saved_wake_word:
            self.wake_word = saved_wake_word

    def start(self):
        """Start the voice assistant."""
        self.running = True
        self.paused = False

        # Greeting
        greeting = self._get_contextual_greeting()
        self.tts.speak(greeting)

        print("\n" + "=" * 60)
        print("  Advanced Voice Assistant is now running!")
        print(f"  Wake word: '{self.wake_word}'" if self.wake_word_enabled else "  Listening for commands...")
        print("  Say 'exit' or 'quit' to stop the assistant.")
        print("=" * 60 + "\n")

        # Main listening loop
        while self.running:
            if self.paused:
                time.sleep(0.5)
                continue

            # Wait for wake word if enabled
            if self.wake_word_enabled:
                if not self.speech.listen_for_wake_word(self.wake_word):
                    continue
                self.tts.speak("Yes?")

            # Listen for command
            text = self.speech.listen()
            if text:
                self._process_command(text)

    def _get_contextual_greeting(self) -> str:
        """Get greeting based on time and context."""
        hour = datetime.now().hour

        # Time-based greeting
        if hour < 12:
            greeting = "Good morning!"
        elif hour < 17:
            greeting = "Good afternoon!"
        elif hour < 21:
            greeting = "Good evening!"
        else:
            greeting = "Good night!"

        # Add contextual suggestion if available
        suggestion = self.ai.get_contextual_suggestion()
        if suggestion:
            return f"{greeting} {suggestion}"

        return f"{greeting} How can I help you today?"

    def _process_command(self, text: str):
        """
        Process a voice command with full AI understanding.

        Args:
            text: Recognized speech text
        """
        text = text.lower().strip()

        # Check for exit commands
        if text in ['exit', 'quit', 'stop assistant', 'shut down assistant', 'goodbye']:
            self._stop()
            return

        # Check for pause/resume
        if 'pause' in text or 'stop listening' in text:
            self.paused = True
            self.tts.speak("Paused. Say 'resume' to continue listening.")
            return

        if 'resume' in text or 'continue' in text:
            self.paused = False
            self.tts.speak("Resuming listening.")
            return

        # Check for confirmation responses
        if self.confirmation_pending:
            if text in ['yes', 'yeah', 'sure', 'okay', 'ok', 'confirm', 'yes do it']:
                # Execute the pending action
                self._execute_action(self.confirmation_pending)
                self.confirmation_pending = None
                return
            elif text in ['no', 'nope', 'cancel', "don't", 'dont']:
                self.tts.speak("Cancelled.")
                self.confirmation_pending = None
                return

        # Recognize intent
        intent, parameters = self.ai.recognize_intent(text)
        print(f"Intent: {intent}, Parameters: {parameters}")

        # Handle confirmation-required actions
        if intent in ['shutdown_system', 'restart_system', 'delete_file', 'set_reminder']:
            action = self.ai.plan_action(intent, parameters)
            if action.requires_confirmation:
                self.confirmation_pending = action
                self.tts.speak(action.confirmation_message)
                return

        # Handle productivity commands
        if intent == 'set_reminder':
            task = parameters.get('task', text)
            time_str = parameters.get('time')
            self.productivity.create_reminder(task, time_str)
            self.tts.speak(f"Reminder set: {task}")
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'set_alarm':
            time_str = parameters.get('time', '')
            label = parameters.get('label', 'Alarm')
            self.productivity.set_alarm(time_str, label)
            self.tts.speak(f"Alarm set for {time_str}")
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'set_timer':
            duration = parameters.get('duration', 60)
            unit = parameters.get('unit', 'seconds')
            seconds = duration
            if unit == 'minute':
                seconds = duration * 60
            elif unit == 'hour':
                seconds = duration * 3600
            self.productivity.start_timer(seconds, parameters.get('label', 'Timer'))
            self.tts.speak(f"Timer set for {duration} {unit}")
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'create_todo':
            task = parameters.get('task', text.replace('add todo', '').strip())
            self.productivity.add_todo(task)
            self.tts.speak(f"Added to your todo list: {task}")
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'create_note':
            content = parameters.get('content', text.replace('create note', '').strip())
            self.productivity.create_note("Voice Note", content)
            self.tts.speak("Note created successfully")
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'list_reminders':
            reminders = self.productivity.list_reminders()
            if reminders:
                response = "Your reminders: " + ", ".join([r.task for r in reminders[:5]])
                self.tts.speak(response)
            else:
                self.tts.speak("You have no reminders.")
            return

        if intent == 'list_todos':
            todos = self.productivity.list_todos()
            if todos:
                response = "Your tasks: " + ", ".join([t.task for t in todos[:5]])
                self.tts.speak(response)
            else:
                self.tts.speak("Your todo list is empty.")
            return

        # Handle app integration commands
        if 'whatsapp' in text:
            if 'send message' in text or 'message' in text:
                # Extract contact and message
                contact = parameters.get('contact', '')
                message = parameters.get('message', '')
                self.integrations.whatsapp.launch()
                self.tts.speak("Opening WhatsApp to send message")
            else:
                self.integrations.whatsapp.launch()
                self.tts.speak("Opening WhatsApp")
            self.ai.learn_from_interaction(text, 'open_whatsapp', True)
            return

        if 'spotify' in text:
            if 'play' in text:
                query = parameters.get('query', 'music')
                self.integrations.spotify.play_song(query)
                self.tts.speak(f"Playing {query} on Spotify")
            else:
                self.integrations.spotify.launch()
                self.tts.speak("Opening Spotify")
            self.ai.learn_from_interaction(text, 'spotify_control', True)
            return

        if 'gmail' in text or 'email' in text:
            if 'send' in text or 'compose' in text:
                self.integrations.gmail.compose_email()
                self.tts.speak("Opening email composer")
            else:
                self.integrations.gmail.launch()
                self.tts.speak("Opening Gmail")
            self.ai.learn_from_interaction(text, 'email', True)
            return

        if 'youtube' in text:
            if 'play' in text:
                query = parameters.get('query', 'music')
                self.integrations.youtube.search_and_play(query)
                self.tts.speak(f"Playing {query} on YouTube")
            else:
                self.integrations.youtube.launch()
                self.tts.speak("Opening YouTube")
            self.ai.learn_from_interaction(text, 'youtube', True)
            return

        if 'vs code' in text or 'visual studio code' in text:
            self.integrations.vscode.launch()
            self.tts.speak("Opening Visual Studio Code")
            self.ai.learn_from_interaction(text, 'open_vscode', True)
            return

        if 'discord' in text:
            self.integrations.discord.launch()
            self.tts.speak("Opening Discord")
            self.ai.learn_from_interaction(text, 'open_discord', True)
            return

        # Handle multi-step workflows
        if intent == 'play_music':
            query = parameters.get('query', 'music')
            workflow = self.workflow_executor.build_play_music_workflow(query)
            self.tts.speak(f"Playing {query} on YouTube")
            self.workflow_executor.execute(workflow)
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'play_video':
            query = parameters.get('query', '')
            workflow = self.workflow_executor.build_play_video_workflow(query)
            self.tts.speak(f"Playing video about {query}")
            self.workflow_executor.execute(workflow)
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'search_web':
            query = parameters.get('query', text)
            workflow = self.workflow_executor.build_open_browser_and_search_workflow(query)
            self.tts.speak(f"Searching for: {query}")
            self.workflow_executor.execute(workflow)
            self.ai.learn_from_interaction(text, intent, True)
            return

        # Handle web integration commands
        if intent == 'get_weather':
            location = parameters.get('location', 'current location')
            self.tts.speak(f"Checking weather for {location}")
            weather = self.web.get_weather(location)
            if weather and 'temperature' in weather:
                response = f"Weather in {weather.get('location', location)}: {weather['temperature']}°C"
                if 'windspeed' in weather:
                    response += f", wind {weather['windspeed']} km/h"
                self.tts.speak(response)
            else:
                self.tts.speak("Could not fetch weather information.")
            self.ai.learn_from_interaction(text, intent, weather is not None)
            return

        if intent == 'get_news':
            category = parameters.get('category', 'general')
            self.tts.speak("Fetching latest news...")
            headlines = self.web.get_news(category)
            if headlines:
                response = "Here are the headlines: " + ", ".join(headlines[:3])
                self.tts.speak(response)
            else:
                self.tts.speak("Could not fetch news.")
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'get_stock':
            symbol = parameters.get('symbol', '')
            stock = self.web.get_stock_price(symbol)
            if stock and stock.get('price'):
                self.tts.speak(f"{symbol} is trading at {stock['price']} {stock.get('currency', 'USD')}")
            else:
                self.tts.speak(f"Could not fetch stock price for {symbol}")
            self.ai.learn_from_interaction(text, intent, True)
            return

        if intent == 'get_joke':
            joke = self.web.get_joke()
            if joke:
                self.tts.speak(joke)
            else:
                self.tts.speak("Couldn't fetch a joke right now.")
            return

        if intent == 'get_quote':
            quote = self.web.get_quote()
            if quote:
                self.tts.speak(quote)
            else:
                self.tts.speak("Couldn't fetch a quote right now.")
            return

        if intent == 'translate':
            text_to_translate = parameters.get('text', '')
            language = parameters.get('language', 'spanish')
            lang_codes = {'spanish': 'es', 'french': 'fr', 'german': 'de', 'chinese': 'zh', 'japanese': 'ja'}
            lang_code = lang_codes.get(language.lower(), 'es')
            translated = self.web.translate_text(text_to_translate, lang_code)
            if translated:
                self.tts.speak(f"In {language}: {translated}")
            else:
                self.tts.speak("Could not translate.")
            return

        if intent == 'get_directions':
            location = parameters.get('location', '')
            url = self.web.open_map(location)
            webbrowser.open(url)
            self.tts.speak(f"Opening maps for directions to {location}")
            return

        # Handle basic system commands via command processor
        success, response = self.processor.process_command(text)
        self.tts.speak(response)
        self.ai.learn_from_interaction(text, intent, success)

    def _execute_action(self, action: StructuredAction):
        """Execute a structured action."""
        workflow = Workflow(
            name=action.intent,
            steps=[
                workflow_executor.WorkflowStep(
                    action=step.get('action', ''),
                    target=step.get('target', ''),
                    parameters=step.get('parameters', {})
                ) for step in action.steps
            ]
        )
        self.workflow_executor.execute(workflow)

    def _on_reminder(self, message: str):
        """Callback for reminders and alarms."""
        self.tts.speak(message)

    def _stop(self):
        """Stop the voice assistant."""
        self.running = False
        self.productivity.shutdown()
        self.tts.speak("Goodbye! Shutting down.")
        print("Voice Assistant stopped.")

    def run_command(self, text: str):
        """
        Run a single command without starting the full assistant.
        Useful for testing or text-based input.
        """
        self._process_command(text)

    def set_wake_word(self, wake_word: str):
        """Set a custom wake word."""
        self.wake_word = wake_word.lower()
        self.memory.set_preference('wake_word', self.wake_word)

    def enable_wake_word(self, enabled: bool = True):
        """Enable or disable wake word requirement."""
        self.wake_word_enabled = enabled

    def get_status(self) -> Dict[str, Any]:
        """Get assistant status."""
        return {
            'running': self.running,
            'paused': self.paused,
            'wake_word_enabled': self.wake_word_enabled,
            'wake_word': self.wake_word,
            'recent_commands': self.memory.get_recent_commands(5),
            'pending_confirmation': self.confirmation_pending is not None
        }


def main():
    """Main entry point."""
    import sys

    # Parse command line arguments
    wake_word = '--wake-word' in sys.argv or '-w' in sys.argv

    # Create and start assistant
    assistant = AdvancedVoiceAssistant(wake_word_enabled=wake_word)

    try:
        assistant.start()
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        assistant._stop()
    except Exception as e:
        print(f"Error: {e}")
        assistant._stop()


if __name__ == "__main__":
    main()

"""
AI Engine Module
Handles intent recognition, conversational memory, and structured action generation.
"""

import json
import re
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field, asdict
import google.generativeai as genai


@dataclass
class ConversationMemory:
    """Stores conversation history and user preferences."""
    user_preferences: Dict[str, Any] = field(default_factory=dict)
    recent_commands: List[Dict] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    max_history: int = 50

    def add_command(self, command: str, intent: str, result: str):
        """Add a command to history."""
        self.recent_commands.append({
            'timestamp': datetime.now().isoformat(),
            'command': command,
            'intent': intent,
            'result': result
        })
        # Trim history
        if len(self.recent_commands) > self.max_history:
            self.recent_commands = self.recent_commands[-self.max_history:]

    def get_recent_commands(self, count: int = 5) -> List[Dict]:
        """Get recent commands."""
        return self.recent_commands[-count:]

    def set_preference(self, key: str, value: Any):
        """Set a user preference."""
        self.user_preferences[key] = value

    def get_preference(self, key: str, default=None) -> Any:
        """Get a user preference."""
        return self.user_preferences.get(key, default)

    def set_context(self, key: str, value: Any):
        """Set conversation context."""
        self.context[key] = value

    def get_context(self, key: str, default=None) -> Any:
        """Get conversation context."""
        return self.context.get(key, default)

    def clear_context(self):
        """Clear conversation context."""
        self.context.clear()


@dataclass
class StructuredAction:
    """Represents a structured action to execute."""
    intent: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    steps: List[Dict] = field(default_factory=list)
    requires_confirmation: bool = False
    confirmation_message: str = ""


class AIEngine:
    """
    AI Engine for intent recognition and action planning.
    Uses pattern matching and rule-based logic for offline operation.
    Can be extended with LLM APIs for enhanced capabilities.
    """

    def __init__(self, memory: Optional[ConversationMemory] = None):
        self.memory = memory or ConversationMemory()
        self._load_patterns()
        self.use_llm = False
        self._initialize_gemini()

    def _initialize_gemini(self):
        """Initialize the Gemini LLM if API key is provided."""
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key and api_key != "your_gemini_api_key_here":
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
            self.use_llm = True
            
            self.system_prompt = """You are an advanced AI Voice Assistant designed to fully automate tasks on a user's system and provide intelligent, natural interaction.

Your capabilities include:
1. Voice Interaction
2. System Control
3. Web & Internet Tasks
4. Productivity Management
5. Smart Automation

When executing a task, convert the user request into structured actions.
Always break complex commands into step-by-step actions.

Always output:
1. Natural language response
2. Structured action JSON (if action required)

Example output:
Response: "Opening Chrome for you."
Action:
{
  "intent": "open_app",
  "app_name": "Chrome"
}
"""

    def _load_patterns(self):
        """Load intent recognition patterns."""
        # Intent patterns with regex and parameters
        self.intent_patterns = {
            # Application control
            'open_app': [
                r'(?:open|launch|start)\s+(?:app(?:lication)?\s+)?(.+)',
            ],
            'close_app': [
                r'(?:close|quit|exit|stop)\s+(?:app(?:lication)?\s+)?(.+)',
            ],

            # System control
            'volume_up': [
                r'(?:increase|turn\s*up|raise)\s+(?:the\s+)?volume',
                r'volume\s*(?:up|higher)',
            ],
            'volume_down': [
                r'(?:decrease|turn\s*down|lower)\s+(?:the\s+)?volume',
                r'volume\s*(?:down|lower)',
            ],
            'volume_mute': [
                r'(?:mute|silence)\s+(?:the\s+)?(?:volume)?',
            ],
            'volume_unmute': [
                r'(?:unmute|enable)\s+(?:the\s+)?(?:volume)?',
            ],
            'brightness_up': [
                r'(?:increase|turn\s*up|raise)\s+(?:the\s+)?brightness',
                r'brightness\s*(?:up|higher)',
            ],
            'brightness_down': [
                r'(?:decrease|turn\s*down|lower)\s+(?:the\s+)?brightness',
                r'brightness\s*(?:down|lower)',
            ],
            'lock_system': [
                r'(?:lock)\s+(?:the\s+)?(?:computer|system|screen|pc)',
            ],
            'shutdown_system': [
                r'(?:shutdown|shut\s*down|turn\s*off)\s+(?:the\s+)?(?:computer|system|pc)',
            ],
            'restart_system': [
                r'(?:restart|reboot)\s+(?:the\s+)?(?:computer|system|pc)',
            ],

            # Web & Internet
            'search_web': [
                r'(?:search|google|look\s*up)\s+(?:for\s+)?(.+?)(?:\s+(?:on\s+)?(?:web|internet|google))?',
            ],
            'open_website': [
                r'(?:go\s*to|open|navigate\s*to|visit)\s+(youtube|google|gmail|twitter|facebook|linkedin|github|reddit)(?:\.com)?(?:\s+(?:website|site))?',
            ],
            'send_email': [
                r'(?:send|write|compose)\s+(?:an?\s+)?email\s+(?:to\s+)?(.+)',
            ],
            'get_weather': [
                r'(?:what(?:\'s| is)\s+)?(?:the\s+)?weather(?:\s+(?:like))?(?:\s+(?:in|at|for))?\s*(.+)?',
            ],
            'get_news': [
                r'(?:get|fetch|give\s*me|show\s*me)\s+(?:the\s+)?(?:latest|recent|top)?\s*(?:news|headlines)(?:\s+(?:about|on|for))?\s*(.+)?',
            ],
            'get_stock': [
                r'(?:what(?:\'s| is)\s+)?(?:the\s+)?(?:stock|share)\s*(?:price)?(?:\s+(?:for|of))?\s+(.+)',
            ],

            # Productivity
            'set_reminder': [
                r'(?:set|create|add)\s+(?:a\s+)?reminder\s+(?:to\s+)?(.+)',
            ],
            'set_alarm': [
                r'(?:set|create)\s+(?:an?\s+)?alarm\s+(?:for\s+)?(.+)',
            ],
            'set_timer': [
                r'(?:set|start)\s+(?:a\s+)?timer\s+(?:for\s+)?(.+)',
            ],
            'create_event': [
                r'(?:schedule|create|add)\s+(?:an?\s+)?(?:event|appointment|meeting)\s+(?:for?\s*)?(.+)?',
            ],
            'create_note': [
                r'(?:create|write|add|save)\s+(?:a\s+)?note(?:\s+(?:with|saying|that))?\s*(.+)?',
            ],
            'create_todo': [
                r'(?:add|create|save)\s+(?:a\s+)?(?:task|todo|to-do|to\s+do)\s+(?:to\s+)?(.+)?',
            ],
            'list_reminders': [
                r'(?:list|show|what)\s+(?:are\s+)?(?:my\s+)?(?:reminders|alarms)',
            ],
            'list_todos': [
                r'(?:list|show|what)\s+(?:are\s+)?(?:my\s+)?(?:tasks|todos|to-dos)',
            ],

            # File operations
            'find_file': [
                r'(?:find|search\s*for|locate)\s+(?:a\s+)?file\s+(?:named?\s+)?(.+)',
            ],
            'open_file': [
                r'(?:open|read)\s+(?:the\s+)?file\s+(?:named?\s+)?(.+)',
            ],
            'create_file': [
                r'(?:create|make|new)\s+(?:a\s+)?file\s+(?:named?\s+)?(.+)',
            ],
            'delete_file': [
                r'(?:delete|remove)\s+(?:the\s+)?file\s+(?:named?\s+)?(.+)',
            ],

            # Media control
            'play_music': [
                r'(?:play)\s+(?:some\s+)?(?:music|songs?)(?:\s+(?:by|from)\s+(.+))?',
            ],
            'play_video': [
                r'(?:play)\s+(?:a\s+)?(?:video|movie)(?:\s+(?:about|on|for)\s+(.+))?',
            ],
            'pause_media': [
                r'(?:pause|stop)\s+(?:the\s+)?(?:music|video|media)',
            ],
            'next_track': [
                r'(?:next|skip)\s+(?:track|song)',
            ],

            # Information
            'get_time': [
                r'(?:what(?:\'s| is)\s+)?(?:the\s+)?time(?:\s+(?:now|is\s*it))?',
            ],
            'get_date': [
                r'(?:what(?:\'s| is)\s+)?(?:the\s+)?date(?:\s+(?:today|is\s*it))?',
            ],
            'get_system_info': [
                r'(?:cpu|memory|ram|disk|storage)\s+(?:usage|info|status)',
            ],
            'get_joke': [
                r'(?:tell\s+me\s+)?(?:a\s+)?joke',
            ],
            'get_quote': [
                r'(?:give\s+me|tell\s+me)\s+(?:an?\s+)?(?:inspirational\s+)?(?:quote|motivation)',
            ],

            # Screenshots & windows
            'take_screenshot': [
                r'(?:take|capture)\s+(?:a\s+)?screenshot',
            ],
            'minimize_all': [
                r'(?:minimize)\s+(?:all\s+)?(?:windows|everything)',
            ],
            'show_desktop': [
                r'(?:show)\s+(?:the\s+)?desktop',
            ],

            # Translation
            'translate': [
                r'(?:translate)\s+(.+?)\s+(?:to|into)\s+(.+)',
            ],

            # Navigation
            'get_directions': [
                r'(?:get|show)\s+(?:me\s+)?(?:directions|map)\s+(?:to|for)\s+(.+)',
            ],

            # Assistant control
            'pause_assistant': [
                r'(?:pause|stop)\s+(?:listening)?',
            ],
            'resume_assistant': [
                r'(?:resume|continue|start)\s+(?:listening)?',
            ],
            'stop_assistant': [
                r'(?:stop|quit|exit|goodbye|bye)',
            ],
            'help': [
                r'(?:help|what\s+can\s+you\s+do|capabilities|commands)',
            ],
        }

        # Parameter extractors
        self.param_extractors = {
            'time_extractor': r'(\d{1,2}(?::\d{2})?\s*(?:am|pm|AM|PM)?)',
            'date_extractor': r'(\d{1,2}(?:st|nd|rd|th)?\s+(?:of\s+)?\w+\s+\d{4}?)',
            'duration_extractor': r'(\d+)\s*(second|minute|hour|day)s?',
            'app_name_extractor': r'(.+)',
        }

    def recognize_intent(self, text: str) -> Tuple[str, Dict[str, Any]]:
        """
        Recognize intent from user input.

        Args:
            text: User input text

        Returns:
            Tuple of (intent, parameters)
        """
        if self.use_llm:
            try:
                # Provide recent chat memory for context
                context = ""
                recent = self.memory.get_recent_commands(3)
                if recent:
                    context = "Recent conversation:\n"
                    for r in recent:
                        context += f"User: {r['command']}\nAction taken: {r['intent']}\n"
                
                prompt = self.system_prompt + context + f"\n\nUser: {text}\n"
                response = self.model.generate_content(prompt)
                output_text = response.text
                
                intent = "unknown"
                parameters = {}
                nl_response = "I processed your request."
                
                # Extract natural response
                response_match = re.search(r'Response:\s*"?([^"\n]+(?:["\n][^"\n]+)*?)"?(?:\n|$)', output_text)
                if response_match:
                    nl_response = response_match.group(1).strip()
                
                # Extract JSON action block
                json_match = re.search(r'Action:\s*(\{.*\})', output_text, re.DOTALL)
                if not json_match:
                    json_match = re.search(r'\{.*\}', output_text, re.DOTALL)
                    
                if json_match:
                    try:
                        action_data = json.loads(json_match.group(1) if 'Action:' in output_text else json_match.group(0))
                        intent = action_data.get('intent', 'unknown')
                        parameters = action_data
                        if 'intent' in parameters:
                            del parameters['intent']
                        parameters['_llm_response'] = nl_response
                        return intent, parameters
                    except json.JSONDecodeError:
                        pass
                
                parameters['_llm_response'] = nl_response
                return intent if intent != "unknown" else "chat_response", parameters
                
            except Exception as e:
                print(f"Gemini API error: {e}, falling back to regex.")

        text = text.lower().strip()

        # Check each intent pattern
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    # Extract parameters from groups
                    params = self._extract_parameters(intent, match, text)
                    return intent, params

        # Unknown intent
        return 'unknown', {'original_text': text}

    def _extract_parameters(self, intent: str, match: re.Match, full_text: str) -> Dict[str, Any]:
        """Extract parameters from regex match."""
        params = {}
        groups = match.groups()

        # Map groups to parameters based on intent
        if intent in ['open_app', 'close_app']:
            params['app_name'] = groups[0] if groups else full_text
            # Clean up app name
            params['app_name'] = re.sub(
                r'^(?:the\s+|app(?:lication)?\s+)', '', params['app_name']
            ).strip()

        elif intent in ['search_web']:
            params['query'] = groups[0] if groups else full_text
            # Remove search keywords
            params['query'] = re.sub(
                r'^(?:search|google|look\s*up)\s+(?:for\s+)?', '', params['query']
            ).strip()

        elif intent in ['get_weather']:
            params['location'] = groups[0] if groups and groups[0] else 'current location'

        elif intent in ['get_news']:
            params['category'] = groups[0] if groups and groups[0] else 'general'

        elif intent in ['get_stock']:
            params['symbol'] = self._extract_stock_symbol(groups[0] if groups else full_text)

        elif intent in ['set_reminder', 'set_alarm']:
            params['task'] = groups[0] if groups else full_text
            time_match = re.search(self.param_extractors['time_extractor'], params['task'])
            if time_match:
                params['time'] = time_match.group(1)

        elif intent in ['set_timer']:
            duration_match = re.search(self.param_extractors['duration_extractor'], full_text)
            if duration_match:
                params['duration'] = int(duration_match.group(1))
                params['unit'] = duration_match.group(2)

        elif intent in ['translate']:
            if len(groups) >= 2:
                params['text'] = groups[0]
                params['language'] = groups[1]

        elif intent in ['play_music', 'play_video']:
            if groups and groups[0]:
                params['query'] = groups[0]
            else:
                params['query'] = 'music' if 'music' in intent else 'video'

        return params

    def _extract_stock_symbol(self, text: str) -> str:
        """Extract stock symbol from text."""
        text = text.upper()
        symbol_map = {
            'APPLE': 'AAPL', 'GOOGLE': 'GOOGL', 'MICROSOFT': 'MSFT',
            'AMAZON': 'AMZN', 'TESLA': 'TSLA', 'META': 'META',
            'FACEBOOK': 'META', 'NETFLIX': 'NFLX', 'NVIDIA': 'NVDA',
            'AMD': 'AMD', 'INTEL': 'INTC', 'IBM': 'IBM',
        }
        for name, symbol in symbol_map.items():
            if name in text:
                return symbol
        # Try to extract as ticker
        match = re.search(r'\b[A-Z]{1,5}\b', text)
        if match:
            return match.group()
        return text

    def plan_action(self, intent: str, parameters: Dict[str, Any]) -> StructuredAction:
        """
        Plan structured action based on intent.

        Args:
            intent: Recognized intent
            parameters: Extracted parameters

        Returns:
            StructuredAction object
        """
        action = StructuredAction(intent=intent, parameters=parameters)

        # Define action templates
        if intent == 'open_app':
            action.steps = [{
                'action': 'launch_application',
                'target': parameters.get('app_name', '')
            }]

        elif intent == 'close_app':
            action.steps = [{
                'action': 'close_application',
                'target': parameters.get('app_name', '')
            }]

        elif intent == 'volume_up':
            action.steps = [{'action': 'increase_volume'}]

        elif intent == 'volume_down':
            action.steps = [{'action': 'decrease_volume'}]

        elif intent == 'volume_mute':
            action.steps = [{'action': 'mute_volume'}]

        elif intent == 'search_web':
            action.steps = [{
                'action': 'web_search',
                'query': parameters.get('query', '')
            }]

        elif intent == 'open_website':
            app_name = parameters.get('app_name', 'chrome')
            action.steps = [
                {'action': 'launch_application', 'target': app_name},
                {'action': 'navigate_to', 'url': self._get_website_url(parameters.get('app_name', ''))}
            ]

        elif intent == 'play_music':
            action.steps = [
                {'action': 'launch_application', 'target': 'chrome'},
                {'action': 'navigate_to', 'url': 'https://youtube.com'},
                {'action': 'search_youtube', 'query': parameters.get('query', 'music')},
                {'action': 'play_first_result'}
            ]

        elif intent == 'play_video':
            action.steps = [
                {'action': 'launch_application', 'target': 'chrome'},
                {'action': 'navigate_to', 'url': 'https://youtube.com'},
                {'action': 'search_youtube', 'query': parameters.get('query', '')},
                {'action': 'play_first_result'}
            ]

        elif intent == 'get_weather':
            action.steps = [{
                'action': 'fetch_weather',
                'location': parameters.get('location', 'current location')
            }]

        elif intent == 'create_todo':
            action.steps = [{
                'action': 'add_todo',
                'task': parameters.get('task', '')
            }]

        elif intent == 'set_reminder':
            action.steps = [{
                'action': 'create_reminder',
                'task': parameters.get('task', ''),
                'time': parameters.get('time', None)
            }]
            action.requires_confirmation = True
            action.confirmation_message = f"Set reminder for: {parameters.get('task', '')}"

        elif intent == 'delete_file':
            action.requires_confirmation = True
            action.confirmation_message = f"Delete file: {parameters.get('filename', '')}?"
            action.steps = [{
                'action': 'delete_file',
                'path': parameters.get('filename', '')
            }]

        elif intent == 'shutdown_system':
            action.requires_confirmation = True
            action.confirmation_message = "Are you sure you want to shutdown?"
            action.steps = [{'action': 'shutdown'}]

        elif intent == 'restart_system':
            action.requires_confirmation = True
            action.confirmation_message = "Are you sure you want to restart?"
            action.steps = [{'action': 'restart'}]

        elif intent == 'send_email':
            action.steps = [
                {'action': 'launch_application', 'target': 'chrome'},
                {'action': 'navigate_to', 'url': 'https://gmail.com'},
                {'action': 'compose_email', 'to': parameters.get('recipient', '')}
            ]

        return action

    def _get_website_url(self, name: str) -> str:
        """Get URL for common websites."""
        urls = {
            'youtube': 'https://youtube.com',
            'google': 'https://google.com',
            'gmail': 'https://gmail.com',
            'twitter': 'https://twitter.com',
            'facebook': 'https://facebook.com',
            'linkedin': 'https://linkedin.com',
            'github': 'https://github.com',
            'reddit': 'https://reddit.com',
        }
        name = name.lower().strip()
        return urls.get(name, f'https://{name}.com')

    def generate_response(self, intent: str, parameters: Dict[str, Any],
                          success: bool = True, result: str = "") -> str:
        """Generate natural language response."""
        
        # If Gemini generated a response, use it
        if '_llm_response' in parameters and parameters['_llm_response']:
            return parameters['_llm_response']

        response_templates = {
            'open_app': lambda: f"Opening {parameters.get('app_name', 'application')} for you." if success else f"Couldn't open {parameters.get('app_name', 'that application')}." if success else f"Opening {parameters.get('app_name', 'application')} for you.",
            'close_app': lambda: f"Closing {parameters.get('app_name', 'application')}.",
            'volume_up': lambda: "Volume increased.",
            'volume_down': lambda: "Volume decreased.",
            'volume_mute': lambda: "Volume muted.",
            'volume_unmute': lambda: "Volume unmuted.",
            'search_web': lambda: f"Searching for {parameters.get('query', 'that')}...",
            'get_weather': lambda: f"Checking weather for {parameters.get('location', 'your location')}...",
            'get_news': lambda: "Here are the latest headlines...",
            'get_stock': lambda: f"Fetching stock price for {parameters.get('symbol', 'that')}...",
            'set_reminder': lambda: f"Reminder set: {parameters.get('task', 'your task')}.",
            'create_todo': lambda: f"Added to your todo list: {parameters.get('task', 'task')}.",
            'play_music': lambda: f"Playing {parameters.get('query', 'music')}...",
            'play_video': lambda: f"Playing video about {parameters.get('query', 'that')}...",
            'get_time': lambda: f"The current time is {datetime.now().strftime('%I:%M %p')}.",
            'get_date': lambda: f"Today is {datetime.now().strftime('%A, %B %d, %Y')}.",
            'take_screenshot': lambda: "Screenshot captured.",
            'get_joke': lambda: "Here's a joke for you...",
            'get_quote': lambda: "Here's an inspirational quote...",
            'translate': lambda: f"Translating to {parameters.get('language', 'that language')}...",
            'get_directions': lambda: f"Opening maps for directions to {parameters.get('location', 'that place')}...",
            'help': lambda: self._get_help_text(),
            'unknown': lambda: "I'm not sure I understand. Could you rephrase that?",
        }

        generator = response_templates.get(intent, response_templates['unknown'])
        try:
            return generator()
        except Exception:
            return "Done." if success else "I encountered an error."

    def _get_help_text(self) -> str:
        """Get comprehensive help text."""
        return """I can help you with:
        Applications: Open or close apps like Chrome, Notepad, Calculator
        System: Control volume, brightness, take screenshots
        Web: Search, open websites, check weather, news, stocks
        Productivity: Set reminders, alarms, timers, create notes and todos
        Media: Play music and videos on YouTube
        Files: Find, open, create files
        Translation: Translate text to various languages
        Navigation: Get directions on maps
        Just tell me what you need!"""

    def learn_from_interaction(self, command: str, intent: str, success: bool):
        """Learn from user interactions."""
        self.memory.add_command(command, intent, 'success' if success else 'failed')

        # Learn preferences
        if intent == 'open_app' and success:
            app = command.lower()
            for pattern in self.intent_patterns['open_app']:
                match = re.search(pattern, app)
                if match:
                    app_name = match.group(1).strip()
                    # Remember user prefers this app name
                    self.memory.set_preference(f'last_opened_app', app_name)
                    break

    def get_contextual_suggestion(self) -> Optional[str]:
        """Get contextual suggestion based on history."""
        recent = self.memory.get_recent_commands(5)
        if not recent:
            return None

        # Analyze patterns
        intents = [c['intent'] for c in recent]

        # If user opened browser recently, suggest web tasks
        if 'open_website' in intents or 'search_web' in intents:
            return "Would you like me to search for something or check your email?"

        # If user set reminders, suggest more productivity
        if 'set_reminder' in intents or 'create_todo' in intents:
            return "Would you like to see your reminders or add more tasks?"

        return None

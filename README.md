# Advanced Voice Assistant for Windows

An AI-powered voice-controlled assistant for Windows with conversational memory, multi-step workflows, productivity features, and cross-app integration.

## Features

### Voice Interaction
- Natural language understanding with intent recognition
- Conversational memory and context awareness
- Personalized responses based on history
- Wake word support ("hey assistant")

### System Control
- Open/close applications (Chrome, VS Code, Notepad, Calculator, etc.)
- Control volume (increase, decrease, mute, unmute)
- Brightness control (requires wmi package)
- Lock, shutdown, restart system
- Window management (minimize, maximize, show desktop)
- Take screenshots

### Web & Internet
- Google search
- Open websites (YouTube, Gmail, GitHub, etc.)
- Weather information (real-time)
- News headlines (BBC, categorized)
- Stock prices (Yahoo Finance)
- Currency conversion
- YouTube search and playback
- Google Maps directions
- Translation (50+ languages)

### Productivity Management
- Set reminders with time
- Set alarms (daily, weekdays, weekends)
- Timers with countdown
- Create and manage todos
- Create and search notes
- Calendar events

### Cross-App Integration
- **WhatsApp**: Send messages, open chats
- **Spotify**: Play songs, artists, playlists, control playback
- **Gmail**: Compose emails, search, open folders
- **YouTube**: Search, play videos, control playback
- **Chrome**: Tabs, bookmarks, history, downloads
- **VS Code**: Open files, folders, terminal, formatting
- **Discord**: Servers, DMs, mute/deafen

### Multi-Step Workflows
Example: "Play relaxing music on YouTube"
1. Opens Chrome
2. Navigates to YouTube
3. Searches for "relaxing music"
4. Plays first result

### Safety & Confirmation
- Confirms before destructive actions (delete files, shutdown)
- Safe operation by default

## Installation

### Prerequisites
- Python 3.8 or higher
- Windows 10/11
- Microphone

### Setup

1. **Install PyAudio** (required for microphone):

   Option A - Using conda:
   ```bash
   conda install pyaudio
   ```

   Option B - Download pre-compiled wheel:
   ```bash
   # Visit https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
   # Download the .whl file matching your Python version
   pip install PyAudio‑0.2.14‑cp3xx‑cp3xx‑win_amd64.whl
   ```

2. **Install Python dependencies**:
   ```bash
   cd voice-assistant
   pip install -r requirements.txt
   ```

3. **Optional: Install brightness control**:
   ```bash
   pip install wmi
   ```

## Usage

### Start the Assistant

```bash
# Basic start (always listening)
python assistant.py

# With wake word (requires "hey assistant" before commands)
python assistant.py --wake-word
```

### Voice Commands

#### Applications
| Command | Action |
|---------|--------|
| "Open Notepad" | Launches Notepad |
| "Launch Calculator" | Opens Calculator |
| "Start Chrome" | Opens Google Chrome |
| "Close Notepad" | Closes Notepad |
| "Open VS Code" | Opens Visual Studio Code |

#### System Controls
| Command | Action |
|---------|--------|
| "Increase volume" | Raises system volume |
| "Decrease volume" | Lowers system volume |
| "Mute volume" | Mutes audio |
| "Increase brightness" | Raises screen brightness |
| "Lock computer" | Locks Windows |
| "Shutdown computer" | Shuts down (with confirmation) |

#### Web & Information
| Command | Action |
|---------|--------|
| "Search for Python tutorials" | Google search |
| "Open YouTube" | Opens YouTube |
| "Weather in New York" | Shows weather |
| "Give me the news" | Latest headlines |
| "Stock price of Apple" | AAPL stock price |
| "Translate hello to Spanish" | Translates text |

#### Productivity
| Command | Action |
|---------|--------|
| "Set reminder to call John at 3 PM" | Creates reminder |
| "Set alarm for 7 AM" | Sets daily alarm |
| "Set timer for 10 minutes" | Starts countdown |
| "Add todo buy groceries" | Adds to todo list |
| "Create note meeting notes" | Creates note |
| "List my reminders" | Shows reminders |
| "List my tasks" | Shows todos |

#### Media & Entertainment
| Command | Action |
|---------|--------|
| "Play music on Spotify" | Opens Spotify, plays music |
| "Play relaxing music on YouTube" | YouTube search and play |
| "Play video about Python" | YouTube video |
| "Tell me a joke" | Random joke |
| "Give me an inspirational quote" | Motivational quote |

#### App Integration
| Command | Action |
|---------|--------|
| "Open WhatsApp" | Launches WhatsApp |
| "Send message on WhatsApp" | Opens WhatsApp for messaging |
| "Open Gmail" | Opens Gmail |
| "Compose email" | Opens email composer |
| "Open Discord" | Launches Discord |

#### Window Management
| Command | Action |
|---------|--------|
| "Take a screenshot" | Captures screen |
| "Minimize all windows" | Shows desktop |
| "Maximize window" | Maximizes current window |
| "Show desktop" | Minimizes everything |

#### Assistant Control
| Command | Action |
|---------|--------|
| "Pause" / "Stop listening" | Temporarily pauses |
| "Resume" / "Continue" | Resumes listening |
| "Exit" / "Quit" / "Goodbye" | Stops assistant |
| "Help" | Lists capabilities |

## Project Structure

```
voice-assistant/
├── assistant.py           # Main application (Advanced)
├── ai_engine.py           # AI intent recognition & memory
├── speech_recognizer.py   # Speech-to-text module
├── text_to_speech.py      # Text-to-speech module
├── command_processor.py   # Basic command processing
├── workflow_executor.py   # Multi-step workflow execution
├── productivity.py        # Reminders, todos, notes, alarms
├── app_integrations.py    # WhatsApp, Spotify, Gmail, etc.
├── web_integration.py     # Web APIs (weather, news, stocks)
├── requirements.txt       # Python dependencies
└── README.md             # Documentation
```

## Structured Actions

The assistant converts voice commands into structured actions:

```json
{
  "intent": "open_app",
  "parameters": {"app_name": "Chrome"},
  "steps": [{"action": "launch_application", "target": "chrome.exe"}]
}
```

```json
{
  "intent": "play_music",
  "parameters": {"query": "relaxing music"},
  "steps": [
    {"action": "launch_application", "target": "chrome"},
    {"action": "navigate_to", "url": "https://youtube.com"},
    {"action": "search_youtube", "query": "relaxing music"},
    {"action": "play_first_result"}
  ]
}
```

## Configuration

### Custom Wake Word

```python
assistant.set_wake_word("ok assistant")
```

### Speech Settings

Edit `text_to_speech.py`:
```python
self._rate = 150  # Words per minute
self._volume = 0.9  # Volume (0.0-1.0)
```

## Troubleshooting

### Microphone not working
1. Check microphone is connected and set as default input
2. Allow microphone access in Windows Privacy settings
3. Run as Administrator if needed

### PyAudio installation fails
- Use conda: `conda install pyaudio`
- Or download wheel from [Gohlke's site](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio)

### Speech recognition errors
- Ensure internet connection (uses Google Speech API)
- Speak clearly, reduce background noise
- Re-calibrate by restarting the assistant

### Brightness control not working
- Install wmi: `pip install wmi`
- Only works on laptops with adjustable displays

## API Reference

### VoiceAssistant Class

```python
assistant = AdvancedVoiceAssistant(wake_word_enabled=True)
assistant.start()              # Start listening
assistant.run_command(text)    # Process single command
assistant.set_wake_word("hey bot")
assistant.get_status()         # Get current status
```

### ProductivityManager

```python
assistant.productivity.create_reminder("Meeting", "3:00 PM")
assistant.productivity.add_todo("Buy groceries", priority="high")
assistant.productivity.set_alarm("07:00", "Wake up", ["weekdays"])
assistant.productivity.start_timer(600, "Work session")
```

### App Integrations

```python
assistant.integrations.spotify.play_song("Bohemian Rhapsody")
assistant.integrations.youtube.search_and_play("Python tutorial")
assistant.integrations.gmail.compose_email("to@example.com", "Subject", "Body")
```

## License

MIT License - Free to use and modify.

## Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
#   v o i c e  
 
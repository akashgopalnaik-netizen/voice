"""
Command Processor Module
Processes recognized speech and executes appropriate actions.
"""

import subprocess
import os
import re
from datetime import datetime
from typing import Optional, Tuple
import pyautogui
import psutil


class CommandProcessor:
    def __init__(self, tts):
        self.tts = tts
        self.apps = {
            'notepad': 'notepad.exe',
            'calculator': 'calc.exe',
            'paint': 'mspaint.exe',
            'wordpad': 'wordpad.exe',
            'browser': self._get_default_browser(),
            'chrome': 'chrome.exe',
            'edge': 'msedge.exe',
            'firefox': 'firefox.exe',
            'explorer': 'explorer.exe',
            'task manager': 'taskmgr.exe',
            'control panel': 'control.exe',
            'settings': 'ms-settings:',
            'terminal': 'cmd.exe',
            'powershell': 'powershell.exe',
            'command prompt': 'cmd.exe',
            'vs code': 'code.exe',
            'visual studio code': 'code.exe',
        }

    def _get_default_browser(self) -> str:
        """Get the default browser executable name."""
        # Default to edge on Windows
        return 'msedge.exe'

    def process_command(self, text: str) -> Tuple[bool, str]:
        """
        Process a voice command and execute the appropriate action.

        Args:
            text: Recognized speech text

        Returns:
            Tuple of (success, response_message)
        """
        text = text.lower().strip()

        # Remove wake words if present
        wake_words = ['hey assistant', 'ok assistant', 'hello assistant']
        for wake in wake_words:
            text = text.replace(wake, '').strip()

        # Command patterns
        commands = [
            # Application launching
            (r'open\s+(\w+\s*\w*)', self._open_app),
            (r'launch\s+(\w+\s*\w*)', self._open_app),
            (r'start\s+(\w+\s*\w*)', self._open_app),

            # System controls
            (r'(increase|turn up)\s+volume', self._increase_volume),
            (r'(decrease|turn down|lower)\s+volume', self._decrease_volume),
            (r'mute\s+volume', self._mute_volume),
            (r'(unmute|enable)\s+volume', self._unmute_volume),
            (r'(increase|turn up|max)\s+brightness', self._increase_brightness),
            (r'(decrease|turn down|lower)\s+brightness', self._decrease_brightness),
            (r'(lock|sleep)\s+(computer|system|pc)', self._lock_system),
            (r'shutdown\s+(computer|system|pc)', self._shutdown_system),
            (r'restart\s+(computer|system|pc)', self._restart_system),

            # File operations
            (r'search\s+for\s+(.+)', self._search_web),
            (r'google\s+(.+)', self._search_web),
            (r'find\s+file\s+(.+)', self._find_file),
            (r'open\s+file\s+(.+)', self._open_file),
            (r'create\s+file\s+(.+)', self._create_file),

            # Time and date
            (r'what\s+(time|is\s+it)', self._get_time),
            (r"what('s| is)\s+the\s+time", self._get_time),
            (r'what\s+(day|date)', self._get_date),
            (r"what('s| is)\s+the\s+date", self._get_date),

            # Wikipedia
            (r'wikipedia\s+(.+)', self._search_wikipedia),
            (r'search\s+wikipedia\s+(.+)', self._search_wikipedia),

            # Web search
            (r'search\s+(.+)\s+on\s+web', self._search_web),

            # System info
            (r'(cpu|memory|disk)\s+(usage|info)', self._get_system_info),

            # Close applications
            (r'close\s+(\w+\s*\w*)', self._close_app),
            (r'quit\s+(\w+\s*\w*)', self._close_app),
            (r'exit\s+(\w+\s*\w*)', self._close_app),

            # Window controls
            (r'minimize\s+(all|everything)', self._minimize_all),
            (r'show\s+desktop', self._show_desktop),
            (r'maximize\s+window', self._maximize_window),
            (r'minimize\s+window', self._minimize_window),

            # Screenshot
            (r'take\s+(a\s+)?screenshot', self._take_screenshot),

            # Help and status
            (r'what\s+can\s+you\s+do', self._list_capabilities),
            (r'help', self._list_capabilities),
            (r'who\s+are\s+you', self._introduce),
        ]

        for pattern, handler in commands:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    groups = match.groups()
                    if len(groups) > 1:
                        result = handler(groups[1] if groups[1] else groups[0])
                    else:
                        result = handler(groups[0] if groups[0] else '')
                    return result
                except Exception as e:
                    return (False, f"Error executing command: {e}")

        return (False, "I didn't understand that command. Say 'help' for available commands.")

    def _open_app(self, app_name: str) -> Tuple[bool, str]:
        """Open an application."""
        app_name = app_name.lower().strip()

        # Check known apps
        for key, value in self.apps.items():
            if key in app_name or app_name in key:
                try:
                    if value.startswith('ms-'):
                        # URI scheme for Windows settings
                        os.startfile(value)
                    else:
                        subprocess.Popen(value)
                    return (True, f"Opening {key}")
                except Exception as e:
                    return (False, f"Could not open {key}: {e}")

        # Try to find and open by name
        try:
            # Try direct execution
            subprocess.Popen([app_name + '.exe'])
            return (True, f"Opening {app_name}")
        except FileNotFoundError:
            # Search in common locations
            common_paths = [
                r'C:\Program Files',
                r'C:\Program Files (x86)',
                os.path.expanduser('~\\AppData\\Local\\Programs'),
            ]
            for base_path in common_paths:
                if os.path.exists(base_path):
                    for root, dirs, files in os.walk(base_path):
                        for f in files:
                            if app_name in f.lower() and f.endswith('.exe'):
                                exe_path = os.path.join(root, f)
                                subprocess.Popen([exe_path])
                                return (True, f"Opening {app_name}")

        return (False, f"Could not find application: {app_name}")

    def _close_app(self, app_name: str) -> Tuple[bool, str]:
        """Close an application."""
        app_name = app_name.lower().strip()

        # Map app names to process names
        process_map = {
            'notepad': 'notepad.exe',
            'calculator': 'calculator.exe',
            'paint': 'mspaint.exe',
            'chrome': 'chrome.exe',
            'edge': 'msedge.exe',
            'firefox': 'firefox.exe',
            'word': 'winword.exe',
            'excel': 'excel.exe',
            'powerpoint': 'powerpnt.exe',
        }

        process_name = process_map.get(app_name, app_name + '.exe')

        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                    proc.terminate()
                    return (True, f"Closed {app_name}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return (False, f"Could not find {app_name} running")

    def _increase_volume(self, _) -> Tuple[bool, str]:
        """Increase system volume."""
        for _ in range(3):
            pyautogui.press('volumeup')
        return (True, "Volume increased")

    def _decrease_volume(self, _) -> Tuple[bool, str]:
        """Decrease system volume."""
        for _ in range(3):
            pyautogui.press('volumedown')
        return (True, "Volume decreased")

    def _mute_volume(self, _) -> Tuple[bool, str]:
        """Mute system volume."""
        pyautogui.press('volumemute')
        return (True, "Volume muted")

    def _unmute_volume(self, _) -> Tuple[bool, str]:
        """Unmute system volume."""
        pyautogui.press('volumemute')
        return (True, "Volume unmuted")

    def _increase_brightness(self, _) -> Tuple[bool, str]:
        """Increase screen brightness (requires wmi on Windows)."""
        try:
            import wmi
            wmi_interface = wmi.WMI()
            for brightness in wmi_interface.Win32_VideoController():
                current = brightness.CurrentBrightness
                if current:
                    brightness.SetBrightness(Brightness=current + 10)
                    return (True, "Brightness increased")
        except ImportError:
            return (False, "Brightness control requires wmi package: pip install wmi")
        except Exception as e:
            return (False, f"Could not adjust brightness: {e}")
        return (False, "Could not adjust brightness")

    def _decrease_brightness(self, _) -> Tuple[bool, str]:
        """Decrease screen brightness."""
        try:
            import wmi
            wmi_interface = wmi.WMI()
            for brightness in wmi_interface.Win32_VideoController():
                current = brightness.CurrentBrightness
                if current and current > 10:
                    brightness.SetBrightness(Brightness=current - 10)
                    return (True, "Brightness decreased")
        except ImportError:
            return (False, "Brightness control requires wmi package")
        except Exception:
            pass
        return (False, "Could not adjust brightness")

    def _lock_system(self, _) -> Tuple[bool, str]:
        """Lock the system."""
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return (True, "System locked")

    def _shutdown_system(self, _) -> Tuple[bool, str]:
        """Shutdown the system."""
        os.system("shutdown /s /t 10")
        return (True, "System will shutdown in 10 seconds. Say 'abort shutdown' to cancel.")

    def _restart_system(self, _) -> Tuple[bool, str]:
        """Restart the system."""
        os.system("shutdown /r /t 10")
        return (True, "System will restart in 10 seconds.")

    def _search_web(self, query: str) -> Tuple[bool, str]:
        """Search the web using default browser."""
        import webbrowser
        from urllib.parse import quote
        url = f"https://www.google.com/search?q={quote(query)}"
        webbrowser.open(url)
        return (True, f"Searching for: {query}")

    def _search_wikipedia(self, query: str) -> Tuple[bool, str]:
        """Search Wikipedia."""
        try:
            import wikipedia
            wikipedia.set_lang("en")
            results = wikipedia.summary(query, sentences=2)
            self.tts.speak(results)
            return (True, f"According to Wikipedia: {results[:100]}...")
        except wikipedia.exceptions.DisambiguationError as e:
            return (True, f"Multiple results found. Did you mean: {e.options[:3]}?")
        except wikipedia.exceptions.PageError:
            return (False, "No Wikipedia page found for that topic.")
        except Exception as e:
            return (False, f"Wikipedia search error: {e}")

    def _find_file(self, filename: str) -> Tuple[bool, str]:
        """Find a file on the system."""
        search_path = os.path.expanduser('~')
        for root, dirs, files in os.walk(search_path):
            for f in files:
                if filename.lower() in f.lower():
                    return (True, f"Found: {os.path.join(root, f)}")
        return (False, f"Could not find file: {filename}")

    def _open_file(self, filepath: str) -> Tuple[bool, str]:
        """Open a file."""
        filepath = os.path.expanduser(filepath)
        if os.path.exists(filepath):
            os.startfile(filepath)
            return (True, f"Opening {filepath}")
        return (False, f"File not found: {filepath}")

    def _create_file(self, filepath: str) -> Tuple[bool, str]:
        """Create a new file."""
        filepath = os.path.expanduser(filepath)
        try:
            with open(filepath, 'w') as f:
                f.write(f"Created by Voice Assistant on {datetime.now()}")
            return (True, f"Created file: {filepath}")
        except Exception as e:
            return (False, f"Error creating file: {e}")

    def _get_time(self, _) -> Tuple[bool, str]:
        """Get current time."""
        now = datetime.now().strftime("%I:%M %p")
        return (True, f"The current time is {now}")

    def _get_date(self, _) -> Tuple[bool, str]:
        """Get current date."""
        now = datetime.now().strftime("%A, %B %d, %Y")
        return (True, f"Today is {now}")

    def _get_system_info(self, info_type: str) -> Tuple[bool, str]:
        """Get system information."""
        info_type = info_type.lower()
        try:
            if 'cpu' in info_type:
                cpu_percent = psutil.cpu_percent(interval=1)
                return (True, f"CPU usage is {cpu_percent}%")
            elif 'memory' in info_type:
                mem = psutil.virtual_memory()
                return (True, f"Memory usage is {mem.percent}%")
            elif 'disk' in info_type:
                disk = psutil.disk_usage('/')
                return (True, f"Disk usage is {disk.percent}%")
        except Exception as e:
            return (False, f"Error getting system info: {e}")
        return (False, "Unknown system info type")

    def _minimize_all(self, _) -> Tuple[bool, str]:
        """Minimize all windows."""
        pyautogui.hotkey('win', 'm')
        return (True, "Minimized all windows")

    def _show_desktop(self, _) -> Tuple[bool, str]:
        """Show desktop."""
        pyautogui.hotkey('win', 'd')
        return (True, "Showing desktop")

    def _maximize_window(self, _) -> Tuple[bool, str]:
        """Maximize current window."""
        pyautogui.hotkey('win', 'up')
        return (True, "Window maximized")

    def _minimize_window(self, _) -> Tuple[bool, str]:
        """Minimize current window."""
        pyautogui.hotkey('win', 'down')
        return (True, "Window minimized")

    def _take_screenshot(self, _) -> Tuple[bool, str]:
        """Take a screenshot."""
        import time
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        time.sleep(1)  # Brief delay
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        return (True, f"Screenshot saved as {filename}")

    def _list_capabilities(self, _) -> Tuple[bool, str]:
        """List assistant capabilities."""
        capabilities = """
        I can help you with:
        - Opening applications like Notepad, Calculator, Chrome, and more
        - System controls like volume and brightness
        - Web searches and Wikipedia lookups
        - File operations like finding and opening files
        - Time and date queries
        - Taking screenshots
        - Window management
        - System information like CPU and memory usage
        Just say a command and I'll do my best to help!
        """
        return (True, capabilities.strip())

    def _introduce(self, _) -> Tuple[bool, str]:
        """Introduce the assistant."""
        return (True, "I'm your Voice Assistant, here to help you control your computer with voice commands.")

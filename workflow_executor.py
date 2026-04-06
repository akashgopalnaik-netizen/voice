"""
Workflow Executor Module
Executes multi-step workflows and handles complex automation tasks.
"""

import time
import subprocess
import os
import webbrowser
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import pyautogui


class ExecutionStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    WAITING_CONFIRMATION = "waiting_confirmation"


@dataclass
class WorkflowStep:
    """Represents a single step in a workflow."""
    action: str
    target: str = ""
    parameters: Dict[str, Any] = None
    status: ExecutionStatus = ExecutionStatus.PENDING
    result: Any = None
    error: Optional[str] = None


@dataclass
class Workflow:
    """Represents a complete workflow with multiple steps."""
    name: str
    steps: List[WorkflowStep]
    status: ExecutionStatus = ExecutionStatus.PENDING
    current_step: int = 0
    result: Any = None


class WorkflowExecutor:
    """Executes multi-step workflows with error handling and retry logic."""

    def __init__(self, tts=None, on_step_complete: Optional[Callable] = None):
        self.tts = tts
        self.on_step_complete = on_step_complete
        self.workflows: Dict[str, Callable] = {}
        self._register_workflows()

    def _register_workflows(self):
        """Register available workflow types."""
        self.workflows = {}

    def execute(self, workflow: Workflow) -> bool:
        """
        Execute a workflow step by step.

        Args:
            workflow: Workflow object to execute

        Returns:
            True if workflow completed successfully
        """
        workflow.status = ExecutionStatus.RUNNING

        for i, step in enumerate(workflow.steps):
            workflow.current_step = i
            step.status = ExecutionStatus.RUNNING

            try:
                result = self._execute_step(step)
                step.result = result
                step.status = ExecutionStatus.COMPLETED

                if self.on_step_complete:
                    self.on_step_complete(i, len(workflow.steps), step.action)

            except Exception as e:
                step.error = str(e)
                step.status = ExecutionStatus.FAILED
                workflow.status = ExecutionStatus.FAILED
                workflow.result = f"Failed at step {i + 1}: {step.action}"
                return False

        workflow.status = ExecutionStatus.COMPLETED
        workflow.result = "All steps completed successfully"
        return True

    def _execute_step(self, step: WorkflowStep) -> Any:
        """Execute a single workflow step."""
        action_handlers = {
            'launch_application': self._launch_app,
            'close_application': self._close_app,
            'navigate_to': self._navigate_to,
            'web_search': self._web_search,
            'search_youtube': self._search_youtube,
            'play_first_result': self._play_first_result,
            'fetch_weather': self._fetch_weather,
            'add_todo': self._add_todo,
            'create_reminder': self._create_reminder,
            'delete_file': self._delete_file,
            'shutdown': self._shutdown,
            'restart': self._restart,
            'compose_email': self._compose_email,
            'increase_volume': self._increase_volume,
            'decrease_volume': self._decrease_volume,
            'mute_volume': self._mute_volume,
            'take_screenshot': self._take_screenshot,
            'type_text': self._type_text,
            'click_element': self._click_element,
            'press_hotkey': self._press_hotkey,
            'wait': self._wait,
        }

        handler = action_handlers.get(step.action)
        if handler:
            params = step.parameters or {}
            if step.target:
                params['target'] = step.target
            return handler(**params)
        else:
            raise ValueError(f"Unknown action: {step.action}")

    # Action handlers
    def _launch_app(self, target: str, **kwargs) -> bool:
        """Launch an application."""
        app_map = {
            'chrome': 'chrome.exe',
            'edge': 'msedge.exe',
            'firefox': 'firefox.exe',
            'notepad': 'notepad.exe',
            'calculator': 'calc.exe',
            'paint': 'mspaint.exe',
            'explorer': 'explorer.exe',
            'task manager': 'taskmgr.exe',
            'terminal': 'cmd.exe',
            'powershell': 'powershell.exe',
            'vs code': 'code.exe',
            'visual studio code': 'code.exe',
            'spotify': 'spotify.exe',
            'discord': 'discord.exe',
            'slack': 'slack.exe',
        }

        target_lower = target.lower()
        exe = app_map.get(target_lower, target)

        try:
            if exe.startswith('http'):
                webbrowser.open(exe)
            else:
                subprocess.Popen(exe)
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to launch {target}: {e}")

    def _close_app(self, target: str, **kwargs) -> bool:
        """Close an application."""
        import psutil
        process_map = {
            'chrome': 'chrome.exe',
            'edge': 'msedge.exe',
            'notepad': 'notepad.exe',
            'calculator': 'calculator.exe',
        }

        process_name = process_map.get(target.lower(), target + '.exe')
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                    proc.terminate()
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return False

    def _navigate_to(self, url: str, **kwargs) -> bool:
        """Navigate to a URL in default browser."""
        webbrowser.open(url)
        return True

    def _web_search(self, query: str, **kwargs) -> bool:
        """Perform a web search."""
        from urllib.parse import quote
        url = f"https://www.google.com/search?q={quote(query)}"
        webbrowser.open(url)
        return True

    def _search_youtube(self, query: str, **kwargs) -> bool:
        """Search YouTube."""
        from urllib.parse import quote
        url = f"https://www.youtube.com/results?search_query={quote(query)}"
        webbrowser.open(url)
        return True

    def _play_first_result(self, **kwargs) -> bool:
        """Play first video result (simulated - opens search results)."""
        # This would require browser automation (Selenium) for full implementation
        time.sleep(0.5)
        pyautogui.press('enter')  # Try to select first result
        return True

    def _fetch_weather(self, location: str, **kwargs) -> Dict:
        """Fetch weather data."""
        try:
            import requests
            from urllib.parse import quote
            geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={quote(location)}&count=1"
            response = requests.get(geocode_url, timeout=10)
            data = response.json()
            if not data.get('results'):
                return {'error': 'Location not found'}

            result = data['results'][0]
            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={result['latitude']}&longitude={result['longitude']}&current_weather=true"
            response = requests.get(weather_url, timeout=10)
            weather_data = response.json()
            return weather_data.get('current_weather', {})
        except Exception as e:
            return {'error': str(e)}

    def _add_todo(self, task: str, **kwargs) -> bool:
        """Add a todo item."""
        # Save to file-based todo list
        try:
            todo_file = os.path.expanduser('~/.voice_assistant_todos.txt')
            os.makedirs(os.path.dirname(todo_file), exist_ok=True)
            with open(todo_file, 'a') as f:
                from datetime import datetime
                f.write(f"[ ] {task} (added: {datetime.now().isoformat()})\n")
            return True
        except Exception:
            return False

    def _create_reminder(self, task: str, time: Optional[str] = None, **kwargs) -> bool:
        """Create a reminder."""
        try:
            reminder_file = os.path.expanduser('~/.voice_assistant_reminders.txt')
            os.makedirs(os.path.dirname(reminder_file), exist_ok=True)
            with open(reminder_file, 'a') as f:
                from datetime import datetime
                f.write(f"[ ] {task} (time: {time or 'none'}, created: {datetime.now().isoformat()})\n")
            return True
        except Exception:
            return False

    def _delete_file(self, path: str, **kwargs) -> bool:
        """Delete a file (with confirmation required before calling)."""
        path = os.path.expanduser(path)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False

    def _shutdown(self, **kwargs) -> bool:
        """Shutdown the system."""
        os.system("shutdown /s /t 5")
        return True

    def _restart(self, **kwargs) -> bool:
        """Restart the system."""
        os.system("shutdown /r /t 5")
        return True

    def _compose_email(self, to: str = "", subject: str = "", body: str = "", **kwargs) -> bool:
        """Open email composer."""
        import webbrowser
        mailto_url = f"mailto:{to}?subject={subject}"
        if body:
            from urllib.parse import quote
            mailto_url += f"&body={quote(body)}"
        webbrowser.open(mailto_url)
        return True

    def _increase_volume(self, **kwargs) -> bool:
        """Increase volume."""
        for _ in range(3):
            pyautogui.press('volumeup')
        return True

    def _decrease_volume(self, **kwargs) -> bool:
        """Decrease volume."""
        for _ in range(3):
            pyautogui.press('volumedown')
        return True

    def _mute_volume(self, **kwargs) -> bool:
        """Mute volume."""
        pyautogui.press('volumemute')
        return True

    def _take_screenshot(self, **kwargs) -> str:
        """Take a screenshot."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        return filename

    def _type_text(self, text: str, delay: float = 0.1, **kwargs) -> bool:
        """Type text using keyboard simulation."""
        pyautogui.write(text, interval=delay)
        return True

    def _click_element(self, x: int = None, y: int = None, button: str = 'left', **kwargs) -> bool:
        """Click at position or on element."""
        if x is not None and y is not None:
            pyautogui.click(x=x, y=y, button=button)
        else:
            pyautogui.click(button=button)
        return True

    def _press_hotkey(self, keys: List[str], **kwargs) -> bool:
        """Press a hotkey combination."""
        pyautogui.hotkey(*keys)
        return True

    def _wait(self, seconds: float = 1.0, **kwargs) -> bool:
        """Wait for specified duration."""
        time.sleep(seconds)
        return True

    # Complex workflow builders
    def build_play_music_workflow(self, query: str = "music") -> Workflow:
        """Build a workflow to play music on YouTube."""
        return Workflow(
            name="play_music",
            steps=[
                WorkflowStep(action='launch_application', target='chrome'),
                WorkflowStep(action='navigate_to', url='https://youtube.com'),
                WorkflowStep(action='search_youtube', query=query),
                WorkflowStep(action='wait', parameters={'seconds': 2}),
                WorkflowStep(action='press_hotkey', parameters={'keys': ['tab']}),
                WorkflowStep(action='press_hotkey', parameters={'keys': ['enter']}),
            ]
        )

    def build_play_video_workflow(self, query: str) -> Workflow:
        """Build a workflow to play a video on YouTube."""
        return Workflow(
            name="play_video",
            steps=[
                WorkflowStep(action='launch_application', target='chrome'),
                WorkflowStep(action='navigate_to', url='https://youtube.com'),
                WorkflowStep(action='search_youtube', query=query),
                WorkflowStep(action='wait', parameters={'seconds': 2}),
                WorkflowStep(action='press_hotkey', parameters={'keys': ['tab']}),
                WorkflowStep(action='press_hotkey', parameters={'keys': ['enter']}),
            ]
        )

    def build_email_workflow(self, recipient: str, subject: str = "", body: str = "") -> Workflow:
        """Build a workflow to send an email."""
        return Workflow(
            name="send_email",
            steps=[
                WorkflowStep(action='launch_application', target='chrome'),
                WorkflowStep(action='navigate_to', url='https://gmail.com'),
                WorkflowStep(action='wait', parameters={'seconds': 3}),
                WorkflowStep(action='compose_email', to=recipient, subject=subject, body=body),
            ]
        )

    def build_open_browser_and_search_workflow(self, query: str, site: str = "") -> Workflow:
        """Build a workflow to open browser and search."""
        if site:
            steps = [
                WorkflowStep(action='launch_application', target='chrome'),
                WorkflowStep(action='navigate_to', url=f'https://{site}.com'),
            ]
        else:
            steps = [
                WorkflowStep(action='launch_application', target='chrome'),
            ]
        steps.append(WorkflowStep(action='web_search', query=query))
        return Workflow(name="search_web", steps=steps)

    def build_file_organization_workflow(self, source_folder: str, file_pattern: str, dest_folder: str) -> Workflow:
        """Build a workflow to organize files."""
        return Workflow(
            name="organize_files",
            steps=[
                WorkflowStep(action='launch_application', target='explorer'),
                WorkflowStep(action='wait', parameters={'seconds': 1}),
                # Note: Full file operations would need additional handlers
            ]
        )

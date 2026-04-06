"""
Productivity Module
Handles reminders, alarms, timers, calendar events, notes, and todos.
"""

import json
import os
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, asdict
import re


@dataclass
class Reminder:
    id: str
    task: str
    time: Optional[datetime]
    created_at: datetime
    completed: bool = False


@dataclass
class Alarm:
    id: str
    time: str  # HH:MM format
    label: str
    days: List[str]  # ['mon', 'tue', etc.] or ['weekdays']
    active: bool = True


@dataclass
class Timer:
    id: str
    duration_seconds: int
    label: str
    start_time: datetime
    remaining_seconds: int
    paused: bool = False


@dataclass
class Todo:
    id: str
    task: str
    created_at: datetime
    completed: bool = False
    priority: str = "normal"  # low, normal, high
    due_date: Optional[datetime] = None


@dataclass
class Note:
    id: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime
    tags: List[str] = None


class ProductivityManager:
    """Manages all productivity features."""

    def __init__(self, data_dir: str = None, on_reminder_callback: Optional[Callable] = None):
        self.data_dir = data_dir or os.path.expanduser('~/.voice_assistant')
        self.on_reminder_callback = on_reminder_callback
        self._ensure_data_dir()

        # In-memory storage
        self.reminders: List[Reminder] = []
        self.alarms: List[Alarm] = []
        self.timers: List[Timer] = []
        self.todos: List[Todo] = []
        self.notes: List[Note] = []

        # Load from disk
        self._load_all()

        # Start background threads
        self._running = True
        self._start_background_tasks()

    def _ensure_data_dir(self):
        """Ensure data directory exists."""
        os.makedirs(self.data_dir, exist_ok=True)

    def _get_file_path(self, name: str) -> str:
        """Get file path for data storage."""
        return os.path.join(self.data_dir, f"{name}.json")

    def _load_all(self):
        """Load all data from disk."""
        self._load_reminders()
        self._load_alarms()
        self._load_todos()
        self._load_notes()

    def _save_all(self):
        """Save all data to disk."""
        self._save_reminders()
        self._save_alarms()
        self._save_todos()
        self._save_notes()

    # Reminder methods
    def _load_reminders(self):
        """Load reminders from disk."""
        try:
            with open(self._get_file_path('reminders'), 'r') as f:
                data = json.load(f)
                self.reminders = [
                    Reminder(
                        id=r['id'],
                        task=r['task'],
                        time=datetime.fromisoformat(r['time']) if r['time'] else None,
                        created_at=datetime.fromisoformat(r['created_at']),
                        completed=r['completed']
                    ) for r in data
                ]
        except (FileNotFoundError, json.JSONDecodeError):
            self.reminders = []

    def _save_reminders(self):
        """Save reminders to disk."""
        with open(self._get_file_path('reminders'), 'w') as f:
            json.dump([
                {
                    'id': r.id,
                    'task': r.task,
                    'time': r.time.isoformat() if r.time else None,
                    'created_at': r.created_at.isoformat(),
                    'completed': r.completed
                } for r in self.reminders
            ], f, indent=2)

    def create_reminder(self, task: str, time_str: Optional[str] = None) -> Reminder:
        """Create a new reminder."""
        reminder_time = None
        if time_str:
            reminder_time = self._parse_time(time_str)

        reminder = Reminder(
            id=str(datetime.now().timestamp()),
            task=task,
            time=reminder_time,
            created_at=datetime.now(),
            completed=False
        )
        self.reminders.append(reminder)
        self._save_reminders()
        return reminder

    def list_reminders(self) -> List[Reminder]:
        """List all reminders."""
        return self.reminders

    def complete_reminder(self, reminder_id: str) -> bool:
        """Mark a reminder as complete."""
        for reminder in self.reminders:
            if reminder.id == reminder_id:
                reminder.completed = True
                self._save_reminders()
                return True
        return False

    def delete_reminder(self, reminder_id: str) -> bool:
        """Delete a reminder."""
        self.reminders = [r for r in self.reminders if r.id != reminder_id]
        self._save_reminders()
        return True

    # Alarm methods
    def _load_alarms(self):
        """Load alarms from disk."""
        try:
            with open(self._get_file_path('alarms'), 'r') as f:
                data = json.load(f)
                self.alarms = [
                    Alarm(
                        id=a['id'],
                        time=a['time'],
                        label=a['label'],
                        days=a['days'],
                        active=a['active']
                    ) for a in data
                ]
        except (FileNotFoundError, json.JSONDecodeError):
            self.alarms = []

    def _save_alarms(self):
        """Save alarms to disk."""
        with open(self._get_file_path('alarms'), 'w') as f:
            json.dump([
                {
                    'id': a.id,
                    'time': a.time,
                    'label': a.label,
                    'days': a.days,
                    'active': a.active
                } for a in self.alarms
            ], f, indent=2)

    def set_alarm(self, time_str: str, label: str = "Alarm", days: List[str] = None) -> Alarm:
        """Set a new alarm."""
        if days is None:
            days = ['everyday']

        alarm = Alarm(
            id=str(datetime.now().timestamp()),
            time=time_str,
            label=label,
            days=days,
            active=True
        )
        self.alarms.append(alarm)
        self._save_alarms()
        return alarm

    def list_alarms(self) -> List[Alarm]:
        """List all alarms."""
        return self.alarms

    def toggle_alarm(self, alarm_id: str) -> bool:
        """Toggle alarm active state."""
        for alarm in self.alarms:
            if alarm.id == alarm_id:
                alarm.active = not alarm.active
                self._save_alarms()
                return True
        return False

    def delete_alarm(self, alarm_id: str) -> bool:
        """Delete an alarm."""
        self.alarms = [a for a in self.alarms if a.id != alarm_id]
        self._save_alarms()
        return True

    # Timer methods
    def start_timer(self, duration_seconds: int, label: str = "Timer") -> Timer:
        """Start a new timer."""
        timer = Timer(
            id=str(datetime.now().timestamp()),
            duration_seconds=duration_seconds,
            label=label,
            start_time=datetime.now(),
            remaining_seconds=duration_seconds,
            paused=False
        )
        self.timers.append(timer)

        # Start timer thread
        threading.Thread(target=self._run_timer, args=(timer,), daemon=True).start()
        return timer

    def _run_timer(self, timer: Timer):
        """Run timer countdown."""
        while timer.remaining_seconds > 0 and not timer.paused:
            time.sleep(1)
            timer.remaining_seconds -= 1

        if timer.remaining_seconds <= 0:
            if self.on_reminder_callback:
                self.on_reminder_callback(f"Timer '{timer.label}' completed!")
            self.timers.remove(timer)

    def pause_timer(self, timer_id: str) -> bool:
        """Pause a timer."""
        for timer in self.timers:
            if timer.id == timer_id:
                timer.paused = True
                return True
        return False

    def resume_timer(self, timer_id: str) -> bool:
        """Resume a paused timer."""
        for timer in self.timers:
            if timer.id == timer_id and timer.paused:
                timer.paused = False
                threading.Thread(target=self._run_timer, args=(timer,), daemon=True).start()
                return True
        return False

    def list_timers(self) -> List[Timer]:
        """List all active timers."""
        return self.timers

    # Todo methods
    def _load_todos(self):
        """Load todos from disk."""
        try:
            with open(self._get_file_path('todos'), 'r') as f:
                data = json.load(f)
                self.todos = [
                    Todo(
                        id=t['id'],
                        task=t['task'],
                        created_at=datetime.fromisoformat(t['created_at']),
                        completed=t['completed'],
                        priority=t.get('priority', 'normal'),
                        due_date=datetime.fromisoformat(t['due_date']) if t.get('due_date') else None
                    ) for t in data
                ]
        except (FileNotFoundError, json.JSONDecodeError):
            self.todos = []

    def _save_todos(self):
        """Save todos to disk."""
        with open(self._get_file_path('todos'), 'w') as f:
            json.dump([
                {
                    'id': t.id,
                    'task': t.task,
                    'created_at': t.created_at.isoformat(),
                    'completed': t.completed,
                    'priority': t.priority,
                    'due_date': t.due_date.isoformat() if t.due_date else None
                } for t in self.todos
            ], f, indent=2)

    def add_todo(self, task: str, priority: str = "normal", due_date: Optional[str] = None) -> Todo:
        """Add a new todo item."""
        todo = Todo(
            id=str(datetime.now().timestamp()),
            task=task,
            created_at=datetime.now(),
            completed=False,
            priority=priority,
            due_date=self._parse_date(due_date) if due_date else None
        )
        self.todos.append(todo)
        self._save_todos()
        return todo

    def list_todos(self, show_completed: bool = False) -> List[Todo]:
        """List todos."""
        if show_completed:
            return self.todos
        return [t for t in self.todos if not t.completed]

    def complete_todo(self, todo_id: str) -> bool:
        """Mark a todo as complete."""
        for todo in self.todos:
            if todo.id == todo_id:
                todo.completed = True
                self._save_todos()
                return True
        return False

    def delete_todo(self, todo_id: str) -> bool:
        """Delete a todo."""
        self.todos = [t for t in self.todos if t.id != todo_id]
        self._save_todos()
        return True

    # Note methods
    def _load_notes(self):
        """Load notes from disk."""
        try:
            with open(self._get_file_path('notes'), 'r') as f:
                data = json.load(f)
                self.notes = [
                    Note(
                        id=n['id'],
                        title=n['title'],
                        content=n['content'],
                        created_at=datetime.fromisoformat(n['created_at']),
                        updated_at=datetime.fromisoformat(n['updated_at']),
                        tags=n.get('tags', [])
                    ) for n in data
                ]
        except (FileNotFoundError, json.JSONDecodeError):
            self.notes = []

    def _save_notes(self):
        """Save notes to disk."""
        with open(self._get_file_path('notes'), 'w') as f:
            json.dump([
                {
                    'id': n.id,
                    'title': n.title,
                    'content': n.content,
                    'created_at': n.created_at.isoformat(),
                    'updated_at': n.updated_at.isoformat(),
                    'tags': n.tags
                } for n in self.notes
            ], f, indent=2)

    def create_note(self, title: str, content: str, tags: List[str] = None) -> Note:
        """Create a new note."""
        note = Note(
            id=str(datetime.now().timestamp()),
            title=title,
            content=content,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            tags=tags or []
        )
        self.notes.append(note)
        self._save_notes()
        return note

    def list_notes(self) -> List[Note]:
        """List all notes."""
        return self.notes

    def get_note(self, note_id: str) -> Optional[Note]:
        """Get a specific note."""
        for note in self.notes:
            if note.id == note_id:
                return note
        return None

    def update_note(self, note_id: str, content: str) -> bool:
        """Update a note's content."""
        for note in self.notes:
            if note.id == note_id:
                note.content = content
                note.updated_at = datetime.now()
                self._save_notes()
                return True
        return False

    def delete_note(self, note_id: str) -> bool:
        """Delete a note."""
        self.notes = [n for n in self.notes if n.id != note_id]
        self._save_notes()
        return True

    # Calendar/Event methods (simplified)
    def create_event(self, title: str, start_time: datetime, end_time: Optional[datetime] = None,
                     location: str = "", description: str = "") -> Dict:
        """Create a calendar event."""
        event = {
            'id': str(datetime.now().timestamp()),
            'title': title,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat() if end_time else None,
            'location': location,
            'description': description,
            'created_at': datetime.now().isoformat()
        }

        # Save to events file
        events_file = self._get_file_path('events')
        try:
            with open(events_file, 'r') as f:
                events = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            events = []

        events.append(event)
        with open(events_file, 'w') as f:
            json.dump(events, f, indent=2)

        return event

    def list_events(self, from_date: Optional[datetime] = None) -> List[Dict]:
        """List upcoming events."""
        events_file = self._get_file_path('events')
        try:
            with open(events_file, 'r') as f:
                events = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

        if from_date:
            events = [
                e for e in events
                if datetime.fromisoformat(e['start_time']) >= from_date
            ]

        return events

    # Utility methods
    def _parse_time(self, time_str: str) -> Optional[datetime]:
        """Parse time string to datetime."""
        time_str = time_str.lower().strip()

        # Handle relative times
        if 'in' in time_str:
            match = re.search(r'(\d+)\s*(minute|hour|day)s?', time_str)
            if match:
                value = int(match.group(1))
                unit = match.group(2)
                if unit == 'minute':
                    return datetime.now() + timedelta(minutes=value)
                elif unit == 'hour':
                    return datetime.now() + timedelta(hours=value)
                elif unit == 'day':
                    return datetime.now() + timedelta(days=value)

        # Handle absolute times (e.g., "3:00 PM", "14:30")
        formats = [
            '%I:%M %p',
            '%I:%M%p',
            '%H:%M',
        ]
        for fmt in formats:
            try:
                parsed = datetime.strptime(time_str, fmt)
                now = datetime.now()
                return parsed.replace(year=now.year, month=now.month, day=now.day)
            except ValueError:
                continue

        return None

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string to datetime."""
        date_str = date_str.lower().strip()

        # Handle relative dates
        if 'tomorrow' in date_str:
            return datetime.now() + timedelta(days=1)
        elif 'next week' in date_str:
            return datetime.now() + timedelta(weeks=1)

        # Handle absolute dates
        formats = [
            '%Y-%m-%d',
            '%m/%d/%Y',
            '%d/%m/%Y',
            '%B %d, %Y',
        ]
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue

        return None

    def _start_background_tasks(self):
        """Start background tasks for checking reminders and alarms."""
        def check_loop():
            while self._running:
                self._check_reminders()
                self._check_alarms()
                time.sleep(30)  # Check every 30 seconds

        threading.Thread(target=check_loop, daemon=True).start()

    def _check_reminders(self):
        """Check for due reminders."""
        now = datetime.now()
        for reminder in self.reminders:
            if not reminder.completed and reminder.time and reminder.time <= now:
                if self.on_reminder_callback:
                    self.on_reminder_callback(f"Reminder: {reminder.task}")
                reminder.completed = True
                self._save_reminders()

    def _check_alarms(self):
        """Check for alarms that should trigger."""
        now = datetime.now()
        current_time = now.strftime('%H:%M')
        current_day = now.strftime('%a').lower()
        weekday_map = {'mon': 0, 'tue': 1, 'wed': 2, 'thu': 3, 'fri': 4, 'sat': 5, 'sun': 6}
        current_weekday = weekday_map.get(current_day, -1)

        for alarm in self.alarms:
            if not alarm.active:
                continue

            if alarm.time != current_time:
                continue

            # Check day
            if 'everyday' in alarm.days:
                should_trigger = True
            elif 'weekdays' in alarm.days and current_weekday < 5:
                should_trigger = True
            elif 'weekends' in alarm.days and current_weekday >= 5:
                should_trigger = True
            elif current_day in alarm.days:
                should_trigger = True
            else:
                should_trigger = False

            if should_trigger and self.on_reminder_callback:
                self.on_reminder_callback(f"Alarm: {alarm.label}")

    def shutdown(self):
        """Shutdown the productivity manager."""
        self._running = False
        self._save_all()

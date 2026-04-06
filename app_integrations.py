"""
Cross-App Integration Module
Provides integration with popular applications like WhatsApp, Spotify, Gmail, etc.
"""

import subprocess
import webbrowser
import os
import re
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote
import pyautogui
import time


class AppIntegration:
    """Base class for app integrations."""

    def is_installed(self, app_name: str) -> bool:
        """Check if an application is installed."""
        import psutil
        for proc in psutil.process_iter(['name']):
            try:
                if app_name.lower() in proc.info['name'].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return False

    def launch(self, app_name: str) -> bool:
        """Launch an application."""
        try:
            subprocess.Popen(app_name)
            return True
        except Exception:
            return False


class WhatsAppIntegration(AppIntegration):
    """WhatsApp desktop/web integration."""

    def __init__(self):
        self.use_web = True  # Use WhatsApp Web by default
        self.base_url = "https://web.whatsapp.com"

    def launch(self) -> bool:
        """Launch WhatsApp."""
        if self.use_web:
            webbrowser.open(self.base_url)
            return True
        else:
            # Try to launch WhatsApp desktop
            try:
                subprocess.Popen("whatsapp")
                return True
            except Exception:
                # Fallback to web
                self.use_web = True
                return webbrowser.open(self.base_url)

    def send_message(self, contact: str, message: str) -> bool:
        """
        Send a message to a contact.
        Note: Full automation requires accessibility permissions.
        This opens the chat and types the message for manual sending.
        """
        self.launch()
        time.sleep(3)  # Wait for WhatsApp to load

        # Search for contact
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.5)
        pyautogui.write(contact)
        time.sleep(1)
        pyautogui.press('enter')
        time.sleep(0.5)

        # Type message
        pyautogui.write(message)

        # Note: Pressing enter to send is optional - user can review first
        # pyautogui.press('enter')

        return True

    def send_message_via_url(self, phone: str, message: str) -> bool:
        """
        Send message using WhatsApp click-to-chat URL.
        Phone should include country code without + (e.g., 1234567890)
        """
        url = f"https://wa.me/{phone}?text={quote(message)}"
        webbrowser.open(url)
        return True

    def open_chat(self, contact: str) -> bool:
        """Open a specific chat."""
        self.launch()
        time.sleep(3)

        # Search for contact
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.5)
        pyautogui.write(contact)
        time.sleep(1)
        pyautogui.press('enter')

        return True

    def get_recent_chats(self) -> List[str]:
        """Get list of recent chats (simplified)."""
        # This would require DOM access or accessibility API
        # For now, return empty list
        return []


class SpotifyIntegration(AppIntegration):
    """Spotify desktop/web integration."""

    def __init__(self):
        self.use_web = False
        self.base_url = "https://open.spotify.com"

    def launch(self) -> bool:
        """Launch Spotify."""
        if self.use_web:
            webbrowser.open(self.base_url)
            return True
        else:
            try:
                subprocess.Popen("spotify")
                return True
            except Exception:
                self.use_web = True
                return webbrowser.open(self.base_url)

    def play_song(self, song_name: str, artist: str = "") -> bool:
        """Play a song on Spotify."""
        self.launch()
        time.sleep(3)

        # Search for song
        search_query = f"{song_name} {artist}".strip()

        # Use keyboard shortcut to search (Ctrl+L in desktop app)
        pyautogui.hotkey('ctrl', 'l')
        time.sleep(0.5)
        pyautogui.write(search_query)
        time.sleep(1)
        pyautogui.press('enter')

        return True

    def play_artist(self, artist_name: str) -> bool:
        """Play an artist's top songs."""
        self.launch()
        time.sleep(3)

        pyautogui.hotkey('ctrl', 'l')
        time.sleep(0.5)
        pyautogui.write(artist_name)
        time.sleep(1)
        pyautogui.press('enter')

        return True

    def play_playlist(self, playlist_name: str) -> bool:
        """Play a playlist."""
        self.launch()
        time.sleep(3)

        pyautogui.hotkey('ctrl', 'l')
        time.sleep(0.5)
        pyautogui.write(playlist_name)
        time.sleep(1)
        pyautogui.press('enter')

        return True

    def pause(self) -> bool:
        """Pause playback."""
        pyautogui.press('playpause')
        return True

    def play(self) -> bool:
        """Resume playback."""
        pyautogui.press('playpause')
        return True

    def next_track(self) -> bool:
        """Skip to next track."""
        pyautogui.press('nexttrack')
        return True

    def previous_track(self) -> bool:
        """Go to previous track."""
        pyautogui.press('prevtrack')
        return True

    def get_current_track(self) -> Optional[Dict[str, str]]:
        """Get currently playing track info."""
        # Would require Spotify API access
        return None


class GmailIntegration(AppIntegration):
    """Gmail web integration."""

    def __init__(self):
        self.base_url = "https://mail.google.com"

    def launch(self) -> bool:
        """Open Gmail."""
        webbrowser.open(self.base_url)
        return True

    def compose_email(self, to: str = "", subject: str = "", body: str = "") -> bool:
        """Open compose window with pre-filled fields."""
        # Use mailto URL for basic compose
        mailto_url = f"{self.base_url}?view=cm&fs=1&to={to}&su={quote(subject)}&body={quote(body)}"
        webbrowser.open(mailto_url)
        return True

    def send_email(self, to: str, subject: str, body: str) -> bool:
        """
        Compose and prepare email for sending.
        Note: Actual sending requires user confirmation for security.
        """
        self.compose_email(to, subject, body)
        return True

    def search_emails(self, query: str) -> List[Dict]:
        """Search emails."""
        search_url = f"{self.base_url}?search={quote(query)}"
        webbrowser.open(search_url)
        return []

    def open_inbox(self) -> bool:
        """Open inbox."""
        webbrowser.open(self.base_url)
        return True

    def open_sent(self) -> bool:
        """Open sent folder."""
        webbrowser.open(f"{self.base_url}?sent")
        return True

    def open_drafts(self) -> bool:
        """Open drafts folder."""
        webbrowser.open(f"{self.base_url}?drafts")
        return True

    def get_unread_count(self) -> int:
        """Get unread email count (requires API access)."""
        # Would require Gmail API
        return 0


class YouTubeIntegration(AppIntegration):
    """YouTube integration."""

    def __init__(self):
        self.base_url = "https://www.youtube.com"

    def launch(self) -> bool:
        """Open YouTube."""
        webbrowser.open(self.base_url)
        return True

    def search(self, query: str) -> bool:
        """Search YouTube."""
        url = f"{self.base_url}/results?search_query={quote(query)}"
        webbrowser.open(url)
        return True

    def play_video(self, video_id: str) -> bool:
        """Play a specific video by ID."""
        url = f"{self.base_url}/watch?v={video_id}"
        webbrowser.open(url)
        return True

    def search_and_play(self, query: str) -> bool:
        """Search for a video and play the first result."""
        self.search(query)
        time.sleep(2)
        # Navigate to first result
        pyautogui.press('tab')
        pyautogui.press('tab')
        pyautogui.press('enter')
        return True

    def open_channel(self, channel_name: str) -> bool:
        """Open a YouTube channel."""
        url = f"{self.base_url}/results?search_query={quote(channel_name)}"
        webbrowser.open(url)
        return True

    def open_playlist(self, playlist_id: str) -> bool:
        """Open a playlist."""
        url = f"{self.base_url}/playlist?list={playlist_id}"
        webbrowser.open(url)
        return True

    def pause(self) -> bool:
        """Pause video."""
        pyautogui.press('space')
        return True

    def play(self) -> bool:
        """Play video."""
        pyautogui.press('space')
        return True

    def toggle_fullscreen(self) -> bool:
        """Toggle fullscreen."""
        pyautogui.press('f')
        return True

    def volume_up(self) -> bool:
        """Increase video volume."""
        pyautogui.press('up')
        return True

    def volume_down(self) -> bool:
        """Decrease video volume."""
        pyautogui.press('down')
        return True

    def seek_forward(self, seconds: int = 10) -> bool:
        """Seek forward."""
        for _ in range(seconds // 5):
            pyautogui.press('right')
        return True

    def seek_backward(self, seconds: int = 10) -> bool:
        """Seek backward."""
        for _ in range(seconds // 5):
            pyautogui.press('left')
        return True


class ChromeIntegration(AppIntegration):
    """Google Chrome integration."""

    def __init__(self):
        self.app_name = "chrome.exe"

    def launch(self) -> bool:
        """Launch Chrome."""
        try:
            subprocess.Popen(self.app_name)
            return True
        except Exception:
            return False

    def open_url(self, url: str) -> bool:
        """Open a URL in Chrome."""
        webbrowser.get('chrome').open(url) if 'chrome' in webbrowser._browsers else webbrowser.open(url)
        return True

    def new_tab(self) -> bool:
        """Open new tab."""
        pyautogui.hotkey('ctrl', 't')
        return True

    def close_tab(self) -> bool:
        """Close current tab."""
        pyautogui.hotkey('ctrl', 'w')
        return True

    def reopen_closed_tab(self) -> bool:
        """Reopen last closed tab."""
        pyautogui.hotkey('ctrl', 'shift', 't')
        return True

    def new_window(self) -> bool:
        """Open new window."""
        pyautogui.hotkey('ctrl', 'n')
        return True

    def new_incognito(self) -> bool:
        """Open new incognito window."""
        pyautogui.hotkey('ctrl', 'shift', 'n')
        return True

    def open_history(self) -> bool:
        """Open browsing history."""
        pyautogui.hotkey('ctrl', 'h')
        return True

    def open_downloads(self) -> bool:
        """Open downloads page."""
        pyautogui.hotkey('ctrl', 'j')
        return True

    def open_bookmarks(self) -> bool:
        """Open bookmarks manager."""
        pyautogui.hotkey('ctrl', 'shift', 'o')
        return True

    def bookmark_page(self) -> bool:
        """Bookmark current page."""
        pyautogui.hotkey('ctrl', 'd')
        return True

    def find_on_page(self, text: str) -> bool:
        """Find text on current page."""
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.3)
        pyautogui.write(text)
        return True

    def zoom_in(self) -> bool:
        """Zoom in."""
        pyautogui.hotkey('ctrl', '+')
        return True

    def zoom_out(self) -> bool:
        """Zoom out."""
        pyautogui.hotkey('ctrl', '-')
        return True

    def reset_zoom(self) -> bool:
        """Reset zoom to 100%."""
        pyautogui.hotkey('ctrl', '0')
        return True


class VSCodeIntegration(AppIntegration):
    """Visual Studio Code integration."""

    def __init__(self):
        self.app_name = "code.exe"

    def launch(self) -> bool:
        """Launch VS Code."""
        try:
            subprocess.Popen(self.app_name)
            return True
        except Exception:
            return False

    def open_file(self, file_path: str) -> bool:
        """Open a file in VS Code."""
        subprocess.Popen([self.app_name, file_path])
        return True

    def open_folder(self, folder_path: str) -> bool:
        """Open a folder in VS Code."""
        subprocess.Popen([self.app_name, folder_path])
        return True

    def new_file(self) -> bool:
        """Create new file."""
        pyautogui.hotkey('ctrl', 'n')
        return True

    def save_file(self) -> bool:
        """Save current file."""
        pyautogui.hotkey('ctrl', 's')
        return True

    def save_all(self) -> bool:
        """Save all files."""
        pyautogui.hotkey('ctrl', 'shift', 's')
        return True

    def open_terminal(self) -> bool:
        """Open integrated terminal."""
        pyautogui.hotkey('ctrl', '`')
        return True

    def toggle_sidebar(self) -> bool:
        """Toggle sidebar visibility."""
        pyautogui.hotkey('ctrl', 'b')
        return True

    def find_in_files(self, search_text: str) -> bool:
        """Open search in files."""
        pyautogui.hotkey('ctrl', 'shift', 'f')
        time.sleep(0.3)
        pyautogui.write(search_text)
        return True

    def quick_open(self, file_name: str) -> bool:
        """Quick open a file."""
        pyautogui.hotkey('ctrl', 'p')
        time.sleep(0.3)
        pyautogui.write(file_name)
        pyautogui.press('enter')
        return True

    def run_task(self) -> bool:
        """Run task."""
        pyautogui.hotkey('ctrl', 'shift', 'p')
        time.sleep(0.5)
        pyautogui.write('Tasks: Run Task')
        pyautogui.press('enter')
        return True

    def format_document(self) -> bool:
        """Format current document."""
        pyautogui.hotkey('shift', 'alt', 'f')
        return True


class DiscordIntegration(AppIntegration):
    """Discord integration."""

    def launch(self) -> bool:
        """Launch Discord."""
        try:
            subprocess.Popen("discord")
            return True
        except Exception:
            return False

    def open_server(self, server_name: str) -> bool:
        """Navigate to a server."""
        self.launch()
        time.sleep(2)
        # Search for server
        pyautogui.hotkey('ctrl', 'k')
        time.sleep(0.3)
        pyautogui.write(server_name)
        pyautogui.press('enter')
        return True

    def open_dm(self, username: str) -> bool:
        """Open direct message with user."""
        self.launch()
        time.sleep(2)
        pyautogui.hotkey('ctrl', 'k')
        time.sleep(0.3)
        pyautogui.write(username)
        pyautogui.press('enter')
        return True

    def send_message(self, message: str) -> bool:
        """Send message in current channel."""
        pyautogui.write(message)
        pyautogui.press('enter')
        return True

    def mute_microphone(self) -> bool:
        """Toggle microphone mute."""
        # Discord default mute key
        pyautogui.press('f18')  # Or configured key
        return True

    def deafen_headphones(self) -> bool:
        """Toggle headphones deafen."""
        pyautogui.press('f19')  # Or configured key
        return True


class IntegrationManager:
    """Manages all app integrations."""

    def __init__(self):
        self.whatsapp = WhatsAppIntegration()
        self.spotify = SpotifyIntegration()
        self.gmail = GmailIntegration()
        self.youtube = YouTubeIntegration()
        self.chrome = ChromeIntegration()
        self.vscode = VSCodeIntegration()
        self.discord = DiscordIntegration()

        self.integrations = {
            'whatsapp': self.whatsapp,
            'spotify': self.spotify,
            'gmail': self.gmail,
            'youtube': self.youtube,
            'chrome': self.chrome,
            'vscode': self.vscode,
            'discord': self.discord,
        }

    def get_integration(self, app_name: str) -> Optional[AppIntegration]:
        """Get integration for an app."""
        return self.integrations.get(app_name.lower())

    def list_integrations(self) -> List[str]:
        """List available integrations."""
        return list(self.integrations.keys())

    def launch_app(self, app_name: str) -> bool:
        """Launch an app by name."""
        integration = self.get_integration(app_name)
        if integration:
            return integration.launch()
        return False

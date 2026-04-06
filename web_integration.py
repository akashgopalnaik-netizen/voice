"""
Web Integration Module
Handles web searches, API calls, and online information retrieval.
"""

import requests
from typing import Optional, Dict, Any
from urllib.parse import quote


class WebIntegration:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def search_google(self, query: str, num_results: int = 5) -> list:
        """
        Search Google and return results.

        Args:
            query: Search query
            num_results: Number of results to return

        Returns:
            List of (title, url, snippet) tuples
        """
        # Note: For production use, consider using Google Custom Search API
        url = f"https://www.google.com/search?q={quote(query)}&num={num_results}"
        try:
            response = self.session.get(url, timeout=10)
            # Simple parsing - for better results, use googlesearch-python
            return [(f"Search results for: {query}", url, "")]
        except Exception as e:
            return [(f"Search error: {e}", "", "")]

    def get_weather(self, location: str) -> Optional[Dict[str, Any]]:
        """
        Get weather information for a location.

        Args:
            location: City name or zip code

        Returns:
            Weather data dict or None
        """
        # Using Open-Meteo (free, no API key required)
        # First, geocode the location
        geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={quote(location)}&count=1"
        try:
            response = self.session.get(geocode_url, timeout=10)
            data = response.json()
            if not data.get('results'):
                return None

            result = data['results'][0]
            lat = result['latitude']
            lon = result['longitude']
            city_name = result['name']

            # Get weather data
            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            response = self.session.get(weather_url, timeout=10)
            weather_data = response.json()

            current = weather_data.get('current_weather', {})
            return {
                'location': city_name,
                'temperature': current.get('temperature'),
                'windspeed': current.get('windspeed'),
                'weather_code': current.get('weathercode'),
                'time': current.get('time')
            }
        except Exception as e:
            print(f"Weather API error: {e}")
            return None

    def get_news(self, category: str = "general") -> list:
        """
        Get news headlines.

        Args:
            category: News category

        Returns:
            List of news headlines
        """
        # Using RSS feed parsing for BBC News (free, no API key)
        feeds = {
            'general': 'http://feeds.bbci.co.uk/news/rss.xml',
            'technology': 'http://feeds.bbci.co.uk/news/technology/rss.xml',
            'business': 'http://feeds.bbci.co.uk/news/business/rss.xml',
            'science': 'http://feeds.bbci.co.uk/news/science_and_environment/rss.xml',
        }
        url = feeds.get(category, feeds['general'])

        try:
            response = self.session.get(url, timeout=10)
            # Simple RSS parsing
            headlines = []
            for item in response.text.split('<item>')[1:6]:  # First 5 items
                title_start = item.find('<title>') + 7
                title_end = item.find('</title>')
                if title_start > 6 and title_end > title_start:
                    headlines.append(item[title_start:title_end])
            return headlines
        except Exception as e:
            return [f"News fetch error: {e}"]

    def get_joke(self) -> Optional[str]:
        """Get a random joke."""
        try:
            response = self.session.get(
                "https://official-joke-api.appspot.com/random_joke",
                timeout=10
            )
            data = response.json()
            return f"{data.get('setup', '')} {data.get('punchline', '')}"
        except Exception:
            return None

    def get_quote(self) -> Optional[str]:
        """Get an inspirational quote."""
        try:
            response = self.session.get(
                "https://api.quotable.io/random",
                timeout=10
            )
            data = response.json()
            return f"{data.get('content', '')} - {data.get('author', '')}"
        except Exception:
            return None

    def translate_text(self, text: str, target_lang: str = "es") -> Optional[str]:
        """
        Translate text to another language.

        Args:
            text: Text to translate
            target_lang: Target language code (es, fr, de, etc.)

        Returns:
            Translated text or None
        """
        # Using MyMemory Translation API (free tier)
        url = f"https://api.mymemory.translated.net/get?q={quote(text)}&langpair=en|{target_lang}"
        try:
            response = self.session.get(url, timeout=10)
            data = response.json()
            return data.get('responseData', {}).get('translatedText')
        except Exception:
            return None

    def get_currency_rate(self, from_currency: str, to_currency: str) -> Optional[float]:
        """
        Get currency exchange rate.

        Args:
            from_currency: Source currency code (USD, EUR, etc.)
            to_currency: Target currency code

        Returns:
            Exchange rate or None
        """
        try:
            url = f"https://api.exchangerate-api.com/v4/latest/{from_currency.upper()}"
            response = self.session.get(url, timeout=10)
            data = response.json()
            rates = data.get('rates', {})
            return rates.get(to_currency.upper())
        except Exception:
            return None

    def get_stock_price(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get stock price information.

        Args:
            symbol: Stock symbol (AAPL, GOOGL, etc.)

        Returns:
            Stock data dict or None
        """
        # Using Yahoo Finance via a public API
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol.upper()}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = self.session.get(url, headers=headers, timeout=10)
            data = response.json()
            result = data.get('chart', {}).get('result', [{}])[0]
            if result:
                meta = result.get('meta', {})
                return {
                    'symbol': symbol.upper(),
                    'price': meta.get('regularMarketPrice'),
                    'currency': meta.get('currency'),
                }
        except Exception:
            pass
        return None

    def search_youtube(self, query: str) -> list:
        """
        Search YouTube videos.

        Args:
            query: Search query

        Returns:
            List of video URLs
        """
        url = f"https://www.youtube.com/results?search_query={quote(query)}"
        return [url]

    def open_map(self, location: str) -> str:
        """
        Get Google Maps URL for a location.

        Args:
            location: Address or place name

        Returns:
            Google Maps URL
        """
        return f"https://www.google.com/maps/search/{quote(location)}"

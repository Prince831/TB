"""
News Filter
Avoids trading during major news events that affect Gold
"""
import requests  # type: ignore
from datetime import datetime, timedelta, time
from typing import List, Dict, Optional
import json


class NewsFilter:
    """Filters out trading during major news events"""

    def __init__(self, news_api_key: str):
        self.api_key = news_api_key
        self.base_url = "https://newsapi.org/v2/everything"

        # Major news events that affect Gold
        self.major_events = [
            "CPI", "Consumer Price Index",
            "FOMC", "Federal Open Market Committee",
            "NFP", "Non-Farm Payrolls",
            "Fed", "Federal Reserve",
            "Inflation", "Interest Rate",
            "GDP", "Gross Domestic Product",
            "Employment", "Unemployment",
            "PMI", "Purchasing Managers Index"
        ]

        # Avoid trading window (hours before/after event)
        self.avoidance_window_hours = 2

        # Cache for news events
        self.news_cache = {}
        self.cache_expiry = timedelta(hours=1)

    def is_news_event(self, current_time: datetime) -> bool:
        """
        Check if current time is near a major news event
        """
        try:
            # Get news events for today
            news_events = self._get_todays_news(current_time.date())

            for event in news_events:
                event_time = event.get('publishedAt')
                if event_time:
                    event_datetime = datetime.fromisoformat(event_time.replace('Z', '+00:00'))

                    # Check if within avoidance window
                    time_diff = abs((current_time - event_datetime).total_seconds() / 3600)
                    if time_diff <= self.avoidance_window_hours:
                        return True

            return False

        except Exception as e:
            print(f"Error checking news events: {e}")
            # If news API fails, err on side of caution for major events
            return self._is_major_news_time(current_time)

    def _get_todays_news(self, date) -> List[Dict]:
        """Get news events for specified date"""
        cache_key = date.isoformat()

        # Check cache
        if cache_key in self.news_cache:
            cached_data, cache_time = self.news_cache[cache_key]
            if datetime.now() - cache_time < self.cache_expiry:
                return cached_data

        # Fetch from API
        try:
            params = {
                'apiKey': self.api_key,
                'q': ' OR '.join(f'"{event}"' for event in self.major_events),
                'from': date.isoformat(),
                'to': (date + timedelta(days=1)).isoformat(),
                'language': 'en',
                'sortBy': 'publishedAt'
            }

            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            articles = data.get('articles', [])

            # Filter relevant articles
            relevant_news = []
            for article in articles:
                title = article.get('title', '').upper()
                description = article.get('description', '').upper()

                if any(event.upper() in title or event.upper() in description
                      for event in self.major_events):
                    relevant_news.append(article)

            # Cache results
            self.news_cache[cache_key] = (relevant_news, datetime.now())

            return relevant_news

        except Exception as e:
            print(f"Failed to fetch news: {e}")
            return []

    def _is_major_news_time(self, current_time: datetime) -> bool:
        """Fallback check for known major news times"""
        # US Economic Calendar (approximate UTC times)
        major_news_times = [
            time(12, 30),  # CPI (usually 8:30 ET = 12:30 UTC)
            time(12, 30),  # FOMC (various times)
            time(12, 30),  # NFP (8:30 ET = 12:30 UTC)
            time(18, 0),   # Fed Speeches (various)
        ]

        current_time_only = current_time.time()

        # Check if within 2 hours of major news times
        for news_time in major_news_times:
            time_diff = abs((datetime.combine(current_time.date(), current_time_only) -
                           datetime.combine(current_time.date(), news_time)).total_seconds() / 3600)
            if time_diff <= self.avoidance_window_hours:
                return True

        return False

    def get_upcoming_news(self, hours_ahead: int = 24) -> List[Dict]:
        """Get list of upcoming news events"""
        current_time = datetime.now()
        end_time = current_time + timedelta(hours=hours_ahead)

        upcoming_news = []

        try:
            # Check next few days
            for days in range((end_time.date() - current_time.date()).days + 1):
                check_date = current_time.date() + timedelta(days=days)
                news_events = self._get_todays_news(check_date)

                for event in news_events:
                    event_time = event.get('publishedAt')
                    if event_time:
                        event_datetime = datetime.fromisoformat(event_time.replace('Z', '+00:00'))
                        if current_time <= event_datetime <= end_time:
                            upcoming_news.append(event)

        except Exception as e:
            print(f"Error getting upcoming news: {e}")

        return upcoming_news

    def is_safe_to_trade(self, current_time: datetime) -> bool:
        """Check if it's safe to trade (no news events)"""
        return not self.is_news_event(current_time)
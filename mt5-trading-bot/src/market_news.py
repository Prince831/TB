"""
Market News Service
Fetches financial news from various sources and analyzes sentiment
"""
import requests  # type: ignore
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import json
from dataclasses import dataclass
import time

try:
    from newsapi import NewsApiClient  # type: ignore
    NEWSAPI_AVAILABLE = True
except ImportError:
    NewsApiClient = None  # type: ignore
    NEWSAPI_AVAILABLE = False

try:
    from bs4 import BeautifulSoup  # type: ignore
    BS4_AVAILABLE = True
except ImportError:
    BeautifulSoup = None  # type: ignore
    BS4_AVAILABLE = False


@dataclass
class NewsItem:
    """Represents a news article"""
    title: str
    description: str
    url: str
    source: str
    published_at: Optional[datetime]
    sentiment: float = 0.0  # -1 to 1, negative to positive


class MarketNewsService:
    """Service for fetching financial news from multiple sources"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.newsapi_key = config.get('newsapi_key', '')
        self.newsapi_client = None

        if NEWSAPI_AVAILABLE and self.newsapi_key:
            try:
                self.newsapi_client = NewsApiClient(api_key=self.newsapi_key)
            except Exception as e:
                print(f"Failed to initialize NewsAPI client: {e}")

        # Financial news sources
        self.sources = [
            'reuters',
            'bloomberg',
            'financial-times',
            'wall-street-journal',
            'cnbc',
            'marketwatch',
            'investing-com',
            'forex-factory'
        ]

    def fetch_newsapi_news(self, query: str = "forex OR gold OR currency OR economy",
                          days_back: int = 1) -> List[NewsItem]:
        """Fetch news from NewsAPI"""
        if not self.newsapi_client:
            return []

        try:
            from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')

            response = self.newsapi_client.get_everything(
                q=query,
                from_param=from_date,
                language='en',
                sort_by='publishedAt',
                page_size=50
            )

            news_items = []
            for article in response.get('articles', []):
                published_at = None
                if article.get('publishedAt'):
                    try:
                        # Remove 'Z' and parse
                        date_str = article['publishedAt'].replace('Z', '+00:00')
                        published_at = datetime.fromisoformat(date_str)
                    except:
                        published_at = datetime.now()

                news_item = NewsItem(
                    title=article.get('title', ''),
                    description=article.get('description', ''),
                    url=article.get('url', ''),
                    source=article.get('source', {}).get('name', 'NewsAPI'),
                    published_at=published_at
                )
                news_items.append(news_item)

            return news_items

        except Exception as e:
            print(f"Error fetching NewsAPI news: {e}")
            return []

    def fetch_rss_news(self) -> List[NewsItem]:
        """Fetch news from RSS feeds of financial sources"""
        rss_feeds = [
            'https://feeds.reuters.com/reuters/businessNews',
            'https://feeds.reuters.com/Reuters/worldNews',
            'https://www.investing.com/rss/news.rss',
            'https://www.forexfactory.com/rss.php',
        ]

        news_items = []

        for feed_url in rss_feeds:
            try:
                import feedparser  # type: ignore
                feed = feedparser.parse(feed_url)

                for entry in feed.entries[:10]:  # Limit to 10 per feed
                    published_at = None
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published_at = datetime(*entry.published_parsed[:6])

                    news_item = NewsItem(
                        title=entry.title if hasattr(entry, 'title') else '',
                        description=entry.description if hasattr(entry, 'description') else '',
                        url=entry.link if hasattr(entry, 'link') else '',
                        source=feed.feed.title if hasattr(feed.feed, 'title') else 'RSS',
                        published_at=published_at
                    )
                    news_items.append(news_item)

            except Exception as e:
                print(f"Error fetching RSS from {feed_url}: {e}")
                continue

        return news_items

    def fetch_web_news(self) -> List[NewsItem]:
        """Fetch news by scraping financial websites"""
        if not BS4_AVAILABLE:
            return []

        news_items = []

        # Forex Factory Calendar (high impact news)
        try:
            url = "https://www.forexfactory.com/calendar"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')

            # Find high impact events
            high_impact = soup.find_all('tr', class_='high')

            for event in high_impact[:5]:  # Limit to 5
                title_elem = event.find('td', class_='event')
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    news_item = NewsItem(
                        title=f"High Impact: {title}",
                        description="High impact economic event on Forex Factory calendar",
                        url="https://www.forexfactory.com/calendar",
                        source="Forex Factory",
                        published_at=datetime.now()
                    )
                    news_items.append(news_item)

        except Exception as e:
            print(f"Error scraping Forex Factory: {e}")

        return news_items

    def fetch_all_news(self) -> List[NewsItem]:
        """Fetch news from all available sources"""
        all_news = []

        # NewsAPI (if available)
        if self.newsapi_client:
            newsapi_news = self.fetch_newsapi_news()
            all_news.extend(newsapi_news)
            print(f"Fetched {len(newsapi_news)} articles from NewsAPI")

        # RSS feeds
        rss_news = self.fetch_rss_news()
        all_news.extend(rss_news)
        print(f"Fetched {len(rss_news)} articles from RSS feeds")

        # Web scraping
        web_news = self.fetch_web_news()
        all_news.extend(web_news)
        print(f"Fetched {len(web_news)} articles from web scraping")

        # Remove duplicates based on title
        seen_titles = set()
        unique_news = []
        for news in all_news:
            if news.title and news.title not in seen_titles:
                seen_titles.add(news.title)
                unique_news.append(news)

        print(f"Total unique news articles: {len(unique_news)}")
        return unique_news

    def filter_financial_news(self, news_items: List[NewsItem]) -> List[NewsItem]:
        """Filter news items to only include financially relevant content"""
        financial_keywords = [
            'forex', 'currency', 'gold', 'silver', 'oil', 'commodity', 'economy',
            'fed', 'ecb', 'boe', 'central bank', 'interest rate', 'inflation',
            'gdp', 'employment', 'trade', 'deficit', 'surplus', 'yield', 'bond',
            'stock', 'market', 'bull', 'bear', 'rally', 'crash', 'volatility'
        ]

        filtered_news = []
        for news in news_items:
            text = f"{news.title} {news.description}".lower()
            if any(keyword in text for keyword in financial_keywords):
                filtered_news.append(news)

        return filtered_news
"""
Sentiment Analysis Module
Analyzes sentiment of news articles using VADER and custom financial sentiment
"""
from typing import List, Dict, Any, Optional
import re
from datetime import datetime, timedelta

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer  # type: ignore
    VADER_AVAILABLE = True
except ImportError:
    SentimentIntensityAnalyzer = None  # type: ignore
    VADER_AVAILABLE = False

try:
    import nltk  # type: ignore
    from nltk.sentiment import SentimentIntensityAnalyzer as NLTKSentimentAnalyzer  # type: ignore
    NLTK_AVAILABLE = True
except ImportError:
    nltk = None  # type: ignore
    NLTKSentimentAnalyzer = None  # type: ignore
    NLTK_AVAILABLE = False

from .market_news import NewsItem


class SentimentAnalyzer:
    """Analyzes sentiment of financial news articles"""

    def __init__(self):
        self.vader_analyzer = None
        self.nltk_analyzer = None

        if VADER_AVAILABLE:
            self.vader_analyzer = SentimentIntensityAnalyzer()
            # Add financial sentiment lexicon
            self._add_financial_lexicon()

        if NLTK_AVAILABLE:
            try:
                nltk.download('vader_lexicon', quiet=True)
                self.nltk_analyzer = NLTKSentimentAnalyzer()
            except:
                pass

    def _add_financial_lexicon(self):
        """Add financial-specific sentiment words to VADER"""
        if not self.vader_analyzer:
            return

        # Positive financial terms
        positive_words = {
            'bullish': 2.0,
            'rally': 1.5,
            'surge': 1.5,
            'jump': 1.0,
            'gain': 1.0,
            'rise': 1.0,
            'climb': 1.0,
            'soar': 2.0,
            'boom': 2.0,
            'recovery': 1.5,
            'growth': 1.5,
            'profit': 1.5,
            'earnings': 1.0,
            'beat': 1.0,
            'upgrade': 1.5,
            'buy': 1.0,
            'long': 0.5,
            'bull': 1.0
        }

        # Negative financial terms
        negative_words = {
            'bearish': -2.0,
            'crash': -2.0,
            'plunge': -1.5,
            'drop': -1.0,
            'fall': -1.0,
            'decline': -1.0,
            'slide': -1.0,
            'tumble': -1.5,
            'slump': -1.5,
            'recession': -2.0,
            'contraction': -1.5,
            'loss': -1.5,
            'deficit': -1.0,
            'debt': -1.0,
            'downgrade': -1.5,
            'sell': -1.0,
            'short': -0.5,
            'bear': -1.0,
            'volatility': -0.5
        }

        # Update VADER lexicon
        self.vader_analyzer.lexicon.update(positive_words)
        self.vader_analyzer.lexicon.update(negative_words)

    def analyze_text_sentiment(self, text: str) -> float:
        """Analyze sentiment of text using available analyzers

        Returns:
            Float between -1 (very negative) and 1 (very positive)
        """
        if not text or not text.strip():
            return 0.0

        sentiments = []

        # VADER analysis
        if self.vader_analyzer:
            try:
                scores = self.vader_analyzer.polarity_scores(text)
                # Convert compound score (-1 to 1) directly
                sentiments.append(scores['compound'])
            except Exception as e:
                print(f"VADER analysis error: {e}")

        # NLTK VADER as backup
        if self.nltk_analyzer and not sentiments:
            try:
                scores = self.nltk_analyzer.polarity_scores(text)
                sentiments.append(scores['compound'])
            except Exception as e:
                print(f"NLTK analysis error: {e}")

        # Simple keyword-based analysis as fallback
        if not sentiments:
            return self._simple_sentiment_analysis(text)

        # Return average of all analyzers
        return sum(sentiments) / len(sentiments)

    def _simple_sentiment_analysis(self, text: str) -> float:
        """Simple keyword-based sentiment analysis"""
        text_lower = text.lower()

        positive_words = [
            'bullish', 'rally', 'surge', 'jump', 'gain', 'rise', 'climb', 'soar',
            'boom', 'recovery', 'growth', 'profit', 'earnings', 'beat', 'upgrade',
            'buy', 'long', 'bull', 'positive', 'strong', 'increase', 'higher'
        ]

        negative_words = [
            'bearish', 'crash', 'plunge', 'drop', 'fall', 'decline', 'slide',
            'tumble', 'slump', 'recession', 'contraction', 'loss', 'deficit',
            'debt', 'downgrade', 'sell', 'short', 'bear', 'negative', 'weak',
            'decrease', 'lower', 'fall'
        ]

        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)

        total_words = positive_count + negative_count
        if total_words == 0:
            return 0.0

        # Return normalized sentiment (-1 to 1)
        return (positive_count - negative_count) / total_words

    def analyze_news_item(self, news_item: NewsItem) -> NewsItem:
        """Analyze sentiment of a single news item"""
        # Combine title and description for analysis
        text_to_analyze = f"{news_item.title} {news_item.description}"

        # Analyze sentiment
        sentiment_score = self.analyze_text_sentiment(text_to_analyze)

        # Update the news item with sentiment
        news_item.sentiment = sentiment_score

        return news_item

    def analyze_news(self, news_items: List[NewsItem]) -> List[NewsItem]:
        """Analyze sentiment of multiple news items"""
        analyzed_news = []

        for news_item in news_items:
            analyzed_item = self.analyze_news_item(news_item)
            analyzed_news.append(analyzed_item)

        return analyzed_news

    def get_market_sentiment(self, news_items: List[NewsItem]) -> Dict[str, Any]:
        """Calculate overall market sentiment from news"""
        if not news_items:
            return {
                'overall_sentiment': 0.0,
                'sentiment_distribution': {'positive': 0, 'neutral': 0, 'negative': 0},
                'average_sentiment': 0.0,
                'news_count': 0
            }

        sentiments = [item.sentiment for item in news_items]

        # Calculate distribution
        positive = sum(1 for s in sentiments if s > 0.1)
        negative = sum(1 for s in sentiments if s < -0.1)
        neutral = len(sentiments) - positive - negative

        # Overall sentiment (weighted average)
        overall_sentiment = sum(sentiments) / len(sentiments)

        # Recency weighting (more recent news has higher weight)
        weighted_sentiment = 0.0
        total_weight = 0.0

        for item in news_items:
            # Weight based on how recent the news is (newer = higher weight)
            if item.published_at:
                hours_old = (datetime.now() - item.published_at).total_seconds() / 3600
                # Exponential decay: news older than 24 hours has reduced weight
                weight = max(0.1, 1.0 / (1 + hours_old / 24))
            else:
                weight = 0.5  # Default weight for news without timestamp

            weighted_sentiment += item.sentiment * weight
            total_weight += weight

        if total_weight > 0:
            weighted_sentiment /= total_weight

        return {
            'overall_sentiment': round(overall_sentiment, 3),
            'weighted_sentiment': round(weighted_sentiment, 3),
            'sentiment_distribution': {
                'positive': positive,
                'neutral': neutral,
                'negative': negative
            },
            'average_sentiment': round(sum(sentiments) / len(sentiments), 3),
            'news_count': len(news_items),
            'sentiment_range': {
                'min': round(min(sentiments), 3),
                'max': round(max(sentiments), 3)
            }
        }

    def filter_high_impact_news(self, news_items: List[NewsItem],
                               min_sentiment_threshold: float = 0.3) -> List[NewsItem]:
        """Filter news items with high sentiment impact"""
        return [item for item in news_items
                if abs(item.sentiment) >= min_sentiment_threshold]

    def get_sentiment_trend(self, news_items: List[NewsItem],
                           hours_window: int = 24) -> Dict[str, Any]:
        """Analyze sentiment trend over time"""
        if not news_items:
            return {'trend': 'neutral', 'change': 0.0}

        # Sort by publication time
        sorted_news = sorted([item for item in news_items if item.published_at],
                           key=lambda x: x.published_at)

        if len(sorted_news) < 2:
            return {'trend': 'neutral', 'change': 0.0}

        # Split into recent and older
        cutoff_time = datetime.now() - timedelta(hours=hours_window)
        recent_news = [item for item in sorted_news if item.published_at >= cutoff_time]
        older_news = [item for item in sorted_news if item.published_at < cutoff_time]

        if not recent_news or not older_news:
            return {'trend': 'neutral', 'change': 0.0}

        recent_avg = sum(item.sentiment for item in recent_news) / len(recent_news)
        older_avg = sum(item.sentiment for item in older_news) / len(older_news)

        change = recent_avg - older_avg

        if change > 0.1:
            trend = 'improving'
        elif change < -0.1:
            trend = 'worsening'
        else:
            trend = 'stable'

        return {
            'trend': trend,
            'change': round(change, 3),
            'recent_average': round(recent_avg, 3),
            'older_average': round(older_avg, 3)
        }
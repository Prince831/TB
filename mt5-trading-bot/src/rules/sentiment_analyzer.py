"""
Sentiment Analyzer
Analyzes market sentiment from news, order flow, and positioning data
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, Optional, List
import re

# Optional import for enhanced sentiment analysis
try:
    from textblob import TextBlob
    TEXTBLOB_AVAILABLE = True
except ImportError:
    TEXTBLOB_AVAILABLE = False


class SentimentAnalyzer:
    """Analyzes market sentiment for Gold trading decisions"""

    def __init__(self, news_api_key: str = None):
        self.news_api_key = news_api_key
        self.base_url = "https://newsapi.org/v2/everything"

        # Sentiment keywords for Gold
        self.bullish_keywords = [
            'gold rally', 'gold surge', 'gold gains', 'gold climbs', 'gold jumps',
            'gold demand', 'gold buying', 'gold investment', 'gold safe haven',
            'gold inflation hedge', 'gold breakout', 'gold momentum'
        ]

        self.bearish_keywords = [
            'gold falls', 'gold drops', 'gold decline', 'gold sell-off', 'gold weakness',
            'gold dumping', 'gold liquidation', 'gold profit taking', 'gold correction',
            'gold pullback', 'gold resistance', 'gold ceiling'
        ]

        # Cache for sentiment data
        self.sentiment_cache = {}
        self.cache_expiry = timedelta(hours=1)

    def get_market_sentiment(self, symbol: str = "XAUUSD") -> Dict:
        """
        Get comprehensive market sentiment analysis
        Returns sentiment score from -1 (bearish) to +1 (bullish)
        """
        sentiment_data = {
            "overall_score": 0.0,
            "news_sentiment": 0.0,
            "order_flow": 0.0,
            "momentum": 0.0,
            "confidence": 0.0,
            "timestamp": datetime.now().isoformat()
        }

        # News sentiment analysis
        if self.news_api_key:
            sentiment_data["news_sentiment"] = self._analyze_news_sentiment()

        # Order flow analysis (would need broker API)
        sentiment_data["order_flow"] = self._analyze_order_flow()

        # Momentum sentiment
        sentiment_data["momentum"] = self._analyze_momentum_sentiment()

        # Calculate overall sentiment score
        weights = {
            "news_sentiment": 0.4,
            "order_flow": 0.3,
            "momentum": 0.3
        }

        sentiment_data["overall_score"] = (
            sentiment_data["news_sentiment"] * weights["news_sentiment"] +
            sentiment_data["order_flow"] * weights["order_flow"] +
            sentiment_data["momentum"] * weights["momentum"]
        )

        # Calculate confidence based on agreement between indicators
        indicators = [sentiment_data["news_sentiment"], sentiment_data["order_flow"], sentiment_data["momentum"]]
        agreement = 1 - (max(indicators) - min(indicators)) / 2  # 0-1 scale
        sentiment_data["confidence"] = agreement

        return sentiment_data

    def _analyze_news_sentiment(self) -> float:
        """Analyze news sentiment for Gold"""
        cache_key = "gold_news_sentiment"

        # Check cache
        if cache_key in self.sentiment_cache:
            cached_data, cache_time = self.sentiment_cache[cache_key]
            if datetime.now() - cache_time < self.cache_expiry:
                return cached_data

        try:
            # Search for Gold-related news
            params = {
                'apiKey': self.news_api_key,
                'q': 'gold OR XAUUSD',
                'language': 'en',
                'sortBy': 'publishedAt',
                'pageSize': 20
            }

            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            articles = data.get('articles', [])

            if not articles:
                sentiment = 0.0
            else:
                sentiment = self._calculate_news_sentiment(articles)

            # Cache result
            self.sentiment_cache[cache_key] = (sentiment, datetime.now())
            return sentiment

        except Exception as e:
            print(f"News sentiment analysis failed: {e}")
            return 0.0

    def _calculate_news_sentiment(self, articles: List[Dict]) -> float:
        """Calculate sentiment from news articles"""
        total_sentiment = 0.0
        article_count = 0

        for article in articles:
            title = article.get('title', '').lower()
            description = article.get('description', '').lower()

            # Combine title and description
            text = f"{title} {description}"

            # Keyword-based sentiment
            bullish_score = sum(1 for keyword in self.bullish_keywords if keyword in text)
            bearish_score = sum(1 for keyword in self.bearish_keywords if keyword in text)

            # TextBlob sentiment analysis (if available)
            if TEXTBLOB_AVAILABLE:
                try:
                    blob = TextBlob(text)
                    textblob_sentiment = blob.sentiment.polarity
                except:
                    textblob_sentiment = 0.0
            else:
                textblob_sentiment = 0.0

            # Combine keyword and TextBlob sentiment
            keyword_sentiment = (bullish_score - bearish_score) / max(bullish_score + bearish_score, 1)
            combined_sentiment = (keyword_sentiment * 0.7) + (textblob_sentiment * 0.3)

            total_sentiment += combined_sentiment
            article_count += 1

        return total_sentiment / max(article_count, 1)

    def _analyze_order_flow(self) -> float:
        """Analyze order flow sentiment (placeholder for broker API integration)"""
        # This would analyze:
        # - Buy vs sell order volume
        # - Large orders vs small orders
        # - Institutional positioning
        # - Retail sentiment indicators

        # For now, return neutral sentiment
        # In a real implementation, this would connect to broker APIs
        return 0.0

    def _analyze_momentum_sentiment(self) -> float:
        """Analyze momentum-based sentiment"""
        # This would analyze:
        # - Short-term price momentum
        # - Volume momentum
        # - RSI momentum
        # - Moving average convergence/divergence

        # For now, return neutral sentiment
        # In a real implementation, this would use market data
        return 0.0

    def get_sentiment_description(self, sentiment_score: float) -> str:
        """Convert sentiment score to human-readable description"""
        if sentiment_score > 0.3:
            return "Very Bullish"
        elif sentiment_score > 0.1:
            return "Bullish"
        elif sentiment_score > -0.1:
            return "Neutral"
        elif sentiment_score > -0.3:
            return "Bearish"
        else:
            return "Very Bearish"

    def should_trade_with_sentiment(self, sentiment_score: float, direction: str) -> bool:
        """Check if sentiment supports the trade direction"""
        if direction == "buy":
            return sentiment_score > -0.2  # Allow trades if not strongly bearish
        elif direction == "sell":
            return sentiment_score < 0.2   # Allow trades if not strongly bullish
        else:
            return True

    def get_sentiment_impact(self, sentiment_score: float) -> Dict:
        """Get sentiment impact on trading parameters"""
        abs_sentiment = abs(sentiment_score)

        if abs_sentiment > 0.3:
            # Strong sentiment - be more aggressive
            return {
                "position_size_multiplier": 1.2,
                "stop_loss_multiplier": 1.1,  # Wider stops
                "take_profit_multiplier": 1.3,  # Higher targets
                "confidence_boost": True
            }
        elif abs_sentiment > 0.1:
            # Moderate sentiment - normal parameters
            return {
                "position_size_multiplier": 1.0,
                "stop_loss_multiplier": 1.0,
                "take_profit_multiplier": 1.0,
                "confidence_boost": False
            }
        else:
            # Weak sentiment - be more conservative
            return {
                "position_size_multiplier": 0.8,
                "stop_loss_multiplier": 0.9,  # Tighter stops
                "take_profit_multiplier": 0.9,  # Lower targets
                "confidence_boost": False
            }
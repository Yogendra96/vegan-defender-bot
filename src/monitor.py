from datetime import datetime, timedelta, timezone

import requests

from src.config import config
from src.db import ReplyDatabase
from src.engine import ResponseEngine


def search_getxapi(query: str, count: int = 30) -> list[dict]:
    url = f"{config.GETXAPI_BASE}{config.SEARCH_ENDPOINT}"
    headers = {"Authorization": f"Bearer {config.GETXAPI_KEY}"}
    params = {
        "query": query,
        "queryType": "Latest",
        "count": str(count),
    }
    resp = requests.get(url, headers=headers, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data.get("data", data.get("tweets", []))


def _is_valid_tweet(tweet: dict) -> bool:
    text = tweet.get("text", tweet.get("full_text", ""))
    if not text:
        return False

    text_lower = text.lower()
    for word in config.EXCLUDE_WORDS:
        if word in text_lower:
            return False

    author = tweet.get("author", tweet.get("user", {}))
    followers = (
        author.get("followers_count")
        or author.get("followers", 0)
        or tweet.get("follower_count", 0)
    )
    if isinstance(followers, int) and followers < config.MIN_FOLLOWER_COUNT:
        return False

    created_at = tweet.get("created_at")
    if created_at:
        try:
            if "T" in created_at:
                tweet_time = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            else:
                tweet_time = datetime.strptime(
                    created_at, "%a %b %d %H:%M:%S %z %Y"
                )
            cutoff = datetime.now(timezone.utc) - timedelta(
                hours=config.MAX_TWEET_AGE_HOURS
            )
            if tweet_time < cutoff:
                return False
        except (ValueError, TypeError):
            pass

    return True


def _extract_tweet_id(tweet: dict) -> str:
    return str(tweet.get("id", tweet.get("id_str", "")))


def _extract_text(tweet: dict) -> str:
    return tweet.get("text", tweet.get("full_text", ""))


def _extract_author_handle(tweet: dict) -> str:
    author = tweet.get("author", tweet.get("user", {}))
    return (
        author.get("screen_name")
        or author.get("username")
        or tweet.get("author_handle", "unknown")
    )


def _extract_followers(tweet: dict) -> int:
    author = tweet.get("author", tweet.get("user", {}))
    return (
        author.get("followers_count")
        or author.get("followers")
        or tweet.get("follower_count", 0)
    )


def scan_and_queue() -> int:
    db = ReplyDatabase(config.REPLY_DB_PATH)
    engine = ResponseEngine()
    queued_count = 0

    for query in config.ATTACK_QUERIES:
        if queued_count >= config.MAX_CANDIDATES_PER_RUN:
            break

        try:
            tweets = search_getxapi(query)
        except requests.RequestException:
            continue

        for tweet in tweets:
            if queued_count >= config.MAX_CANDIDATES_PER_RUN:
                break

            tweet_id = _extract_tweet_id(tweet)
            if not tweet_id:
                continue
            if db.is_already_replied(tweet_id):
                continue
            if db.is_already_queued(tweet_id):
                continue
            if not _is_valid_tweet(tweet):
                continue

            text = _extract_text(tweet)
            if not text:
                continue

            match = engine.select_response(text)
            if match is None:
                continue

            db.add_to_queue(
                tweet_id=tweet_id,
                tweet_text=text[:500],
                author_handle=_extract_author_handle(tweet),
                author_followers=_extract_followers(tweet),
                response_text=match["response_text"],
                response_type=match["response_type"],
                myth_key=match["myth_key"],
                confidence=match["confidence"],
            )
            queued_count += 1

    return queued_count

import os
from pathlib import Path

import dotenv

ROOT = Path(__file__).resolve().parent.parent
dotenv.load_dotenv(ROOT / ".env")


class Config:
    GETXAPI_KEY: str = os.getenv("GETXAPI_KEY", "")
    X_AUTH_TOKEN: str = os.getenv("X_AUTH_TOKEN", "")

    BOT_USERNAME: str = os.getenv("BOT_USERNAME", "vegan_defender_bot")
    APPROVAL_MODE: str = os.getenv("APPROVAL_MODE", "manual")
    MAX_SCAN_COUNT: int = int(os.getenv("MAX_SCAN_COUNT", "50"))
    SCAN_INTERVAL_MINUTES: int = int(os.getenv("SCAN_INTERVAL_MINUTES", "15"))

    REPLY_DB_PATH: Path = ROOT / os.getenv("REPLY_DB_PATH", "data/replies.db")
    QUEUE_PATH: Path = ROOT / os.getenv("QUEUE_PATH", "data/queue.json")
    KNOWLEDGE_DIR: Path = ROOT / "knowledge"

    # GetXAPI endpoints
    GETXAPI_BASE: str = "https://api.getxapi.com"
    SEARCH_ENDPOINT: str = "/twitter/tweet/advanced_search"
    CREATE_ENDPOINT: str = "/twitter/tweet/create"

    # Search queries
    ATTACK_QUERIES: list[str] = [
        "vegans are OR veganism is",
        "vegan bashing OR hate vegans",
        "plants feel pain",
        "vegan is expensive",
        "need meat to survive",
        "where do you get protein",
        "vegan deficient OR soy estrogen",
        "almond milk water waste",
        "animal agriculture not climate",
        "meat tastes good",
        "human biology needs meat",
        "b12 deficiency vegan",
        "vegans are preachy",
        "carnivore diet",
        "factory farming necessary",
    ]

    # Filters
    MIN_FOLLOWER_COUNT: int = 50
    MAX_TWEET_AGE_HOURS: int = 24
    EXCLUDE_WORDS: set[str] = {"bot", "ai", "chatgpt"}

    # Candidate responses per search run
    MAX_CANDIDATES_PER_RUN: int = 10


config = Config()

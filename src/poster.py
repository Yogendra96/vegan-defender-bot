import requests

from src.config import config
from src.db import ReplyDatabase


def post_reply(tweet_id: str, response_text: str) -> bool:
    url = f"{config.GETXAPI_BASE}{config.CREATE_ENDPOINT}"
    headers = {"Authorization": f"Bearer {config.GETXAPI_KEY}"}
    payload = {
        "auth_token": config.X_AUTH_TOKEN,
        "text": response_text,
        "reply_to_tweet_id": tweet_id,
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    if resp.status_code == 200:
        return True
    return False


def post_approved_replies() -> int:
    db = ReplyDatabase(config.REPLY_DB_PATH)
    queue = db.get_pending_queue()
    posted_count = 0

    for item in queue:
        if item["status"] != "pending":
            continue

        result = db.approve_reply(item["id"])
        if result is None:
            continue

        success = post_reply(result["tweet_id"], result["response_text"])
        status = "posted" if success else "failed"
        db.mark_posted(result["reply_id"], status)
        if success:
            posted_count += 1

    return posted_count

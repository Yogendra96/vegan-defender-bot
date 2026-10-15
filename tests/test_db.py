from pathlib import Path

from src.db import ReplyDatabase


def test_reply_database_flow(tmp_path: Path):
    db_file = tmp_path / "test_replies.db"
    db = ReplyDatabase(db_file)

    # Initially empty
    assert db.get_pending_queue() == []
    assert not db.is_already_replied("tweet_1")
    assert not db.is_already_queued("tweet_1")

    # Add to queue
    db.add_to_queue(
        tweet_id="tweet_1",
        tweet_text="plants feel pain too!",
        author_handle="plant_fan",
        author_followers=250,
        response_text="Plants lack a central nervous system and nociceptors.",
        response_type="fact",
        myth_key="plants_feel_pain",
        confidence=0.95,
    )

    assert db.is_already_queued("tweet_1")
    assert not db.is_already_replied("tweet_1")

    queue = db.get_pending_queue()
    assert len(queue) == 1
    item = queue[0]
    assert item["tweet_id"] == "tweet_1"
    assert item["author_handle"] == "plant_fan"
    assert item["status"] == "pending"
    assert item["confidence"] == 0.95

    # Approve item
    res = db.approve_reply(item["id"])
    assert res is not None
    assert res["tweet_id"] == "tweet_1"
    assert "reply_id" in res

    # Queue should now be empty of pending items
    assert db.get_pending_queue() == []
    # Now it is in replies table
    assert db.is_already_replied("tweet_1")

    # Mark posted
    db.mark_posted(res["reply_id"], status="posted")


def test_reject_reply(tmp_path: Path):
    db_file = tmp_path / "test_replies_reject.db"
    db = ReplyDatabase(db_file)

    db.add_to_queue(
        tweet_id="tweet_2",
        tweet_text="where do you get protein?",
        author_handle="gym_bro",
        author_followers=500,
        response_text="Lentils, beans, tofu, tempeh, peas.",
        response_type="fact",
        myth_key="protein_myth",
        confidence=0.92,
    )

    queue = db.get_pending_queue()
    assert len(queue) == 1
    item_id = queue[0]["id"]

    db.reject_reply(item_id)
    assert db.get_pending_queue() == []

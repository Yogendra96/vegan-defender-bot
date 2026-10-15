from src.config import Config, config


def test_config_defaults():
    assert isinstance(config, Config)
    assert config.GETXAPI_BASE == "https://api.getxapi.com"
    assert config.SEARCH_ENDPOINT == "/twitter/tweet/advanced_search"
    assert config.CREATE_ENDPOINT == "/twitter/tweet/create"
    assert len(config.ATTACK_QUERIES) > 0
    assert config.MIN_FOLLOWER_COUNT >= 0
    assert config.MAX_TWEET_AGE_HOURS > 0
    assert "bot" in config.EXCLUDE_WORDS

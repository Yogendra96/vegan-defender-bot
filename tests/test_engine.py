from src.engine import ResponseEngine, _parse_responses


def test_parse_responses():
    sample_md = """## A test title
**Type:** wit
**Tags:** fun, humor

Here is the body of the witty response.

## Another title
**Type:** fact
**Tags:** science

Here is the factual body.
"""
    parsed = _parse_responses(sample_md)
    assert len(parsed) == 2
    assert parsed[0]["title"] == "A test title"
    assert parsed[0]["type"] == "wit"
    assert "fun" in parsed[0]["tags"]
    assert "body of the witty response" in parsed[0]["text"]

    assert parsed[1]["title"] == "Another title"
    assert parsed[1]["type"] == "fact"
    assert "science" in parsed[1]["tags"]
    assert "factual body" in parsed[1]["text"]


def test_response_engine_loading():
    engine = ResponseEngine()
    assert len(engine.myths) >= 10


def test_response_engine_matching():
    engine = ResponseEngine()

    match_plants = engine.match("plants feel pain though")
    assert match_plants is not None
    assert match_plants["myth_key"] == "plants_feel_pain"
    assert match_plants["confidence"] > 0.7
    assert len(match_plants["response_text"]) > 0

    match_protein = engine.match("where do you get protein on vegan diet")
    assert match_protein is not None
    assert match_protein["myth_key"] == "protein_myth"
    assert match_protein["confidence"] > 0.7

    match_nonsense = engine.match("quantum mechanical wavefunction superposition in a box")
    # Low or no match
    if match_nonsense is not None:
        assert match_nonsense["confidence"] < 0.45

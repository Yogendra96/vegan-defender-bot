import random
from pathlib import Path
from typing import Any, Optional

import yaml
from sentence_transformers import SentenceTransformer, util

from src.config import config

_MODEL: Optional[SentenceTransformer] = None


def _get_model() -> SentenceTransformer:
    global _MODEL
    if _MODEL is None:
        _MODEL = SentenceTransformer("all-MiniLM-L6-v2")
    return _MODEL


def _load_yaml(path: Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def _load_md(path: Path) -> str:
    return path.read_text().strip()


def _load_all_myths() -> list[dict]:
    myths_dir = config.KNOWLEDGE_DIR / "myths"
    responses_dir = config.KNOWLEDGE_DIR / "responses"
    myths = []
    for fpath in sorted(myths_dir.glob("*.yaml")):
        myth = _load_yaml(fpath)
        key = fpath.stem
        resp_path = responses_dir / f"{key}.md"
        if resp_path.exists():
            myth["_key"] = key
            myth["_responses"] = _load_md(resp_path)
            myths.append(myth)
    return myths


def _parse_responses(md_text: str) -> list[dict]:
    lines = md_text.split("\n")
    responses: list[dict[str, Any]] = []
    current: dict[str, Any] = {}
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## "):
            if current:
                responses.append(current)
            current = {"title": stripped[3:].strip(), "type": "", "text": ""}
        elif stripped.startswith("**Type:**"):
            current["type"] = stripped.replace("**Type:**", "").strip()
        elif stripped.startswith("**Tags:**"):
            current["tags"] = [
                t.strip() for t in stripped.replace("**Tags:**", "").split(",")
            ]
        elif current:
            if current.get("text"):
                current["text"] += "\n" + stripped
            else:
                current["text"] = stripped
    if current:
        responses.append(current)
    return responses


class ResponseEngine:
    def __init__(self):
        self.myths = _load_all_myths()
        self.model = _get_model()
        self._build_embeddings()

    def _build_embeddings(self):
        myth_examples: list[str] = []
        self._myth_map: list[str] = []
        for myth in self.myths:
            examples = myth.get("examples", [])
            if isinstance(examples, str):
                examples = [examples]
            for ex in examples:
                myth_examples.append(ex)
                self._myth_map.append(myth["_key"])
        self._myth_embeddings = (
            self.model.encode(myth_examples, convert_to_tensor=True)
            if myth_examples
            else None
        )

    def match(self, tweet_text: str) -> Optional[dict]:
        if self._myth_embeddings is None:
            return None
        tweet_embedding = self.model.encode(
            tweet_text, convert_to_tensor=True
        )
        scores = util.cos_sim(tweet_embedding, self._myth_embeddings)[0]
        best_idx = int(scores.argmax().item())
        best_score: float = scores[best_idx].item()
        if best_score < 0.3:
            return None
        myth_key = self._myth_map[best_idx]
        myth = next(m for m in self.myths if m["_key"] == myth_key)
        responses = _parse_responses(myth["_responses"])
        raw_type = myth.get("response_type", ["fact"])
        target_types: list[str] = (
            [raw_type] if isinstance(raw_type, str) else list(raw_type)
        )
        candidates = [
            r
            for r in responses
            if any(t in r.get("type", "").lower() for t in target_types)
        ]
        if not candidates:
            candidates = responses
        chosen = random.choice(candidates) if candidates else None
        if chosen is None:
            return None
        return {
            "myth_key": myth_key,
            "myth_title": myth.get("title", myth_key),
            "response_type": chosen.get("type", target_types[0]),
            "response_text": chosen["text"],
            "sources": myth.get("sources", []),
            "confidence": round(best_score, 3),
        }

    def select_response(
        self, tweet_text: str, preferred_type: Optional[str] = None
    ) -> Optional[dict]:
        match = self.match(tweet_text)
        if match is None:
            return None
        if preferred_type and match["response_type"] != preferred_type:
            return None
        return match

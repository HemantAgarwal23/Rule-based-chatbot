from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class MatchResult:
    intent: str
    score: float
    groups: dict[str, str]
    response: str
    end_conversation: bool


class RuleBasedChatbot:
    """
    A minimal rule-based chatbot.

    Core idea:
    - Each intent has multiple regex patterns.
    - The bot tries all patterns; each match adds to that intent's score.
    - The best intent above a threshold is selected.
    - A response is chosen and formatted using any captured regex named groups (slots).
    """

    def __init__(self, rules: dict[str, Any]) -> None:
        self.rules = rules
        settings = rules.get("settings", {})
        self.min_confidence = float(settings.get("min_confidence", 0.55))
        self.max_suggestions = int(settings.get("max_suggestions", 3))
        self.case_insensitive = bool(settings.get("case_insensitive", True))

        self._compiled: list[dict[str, Any]] = []
        self._memory: dict[str, str] = {}

        flags = re.IGNORECASE if self.case_insensitive else 0
        for intent in rules.get("intents", []):
            compiled_patterns = [re.compile(p, flags=flags) for p in intent.get("patterns", [])]
            self._compiled.append(
                {
                    "name": intent.get("name", ""),
                    "patterns": compiled_patterns,
                    "responses": intent.get("responses", []),
                    "end_conversation": bool(intent.get("end_conversation", False)),
                    "slots": intent.get("slots", []),
                }
            )

    @staticmethod
    def from_json_file(path: str | Path) -> "RuleBasedChatbot":
        p = Path(path)
        rules = json.loads(p.read_text(encoding="utf-8"))
        return RuleBasedChatbot(rules)

    @property
    def memory(self) -> dict[str, str]:
        return dict(self._memory)

    def _score_intent(self, message: str, intent: dict[str, Any]) -> tuple[float, dict[str, str]]:
        hits = 0
        groups: dict[str, str] = {}

        for pattern in intent["patterns"]:
            m = pattern.search(message)
            if not m:
                continue
            hits += 1
            for k, v in m.groupdict().items():
                if v is None:
                    continue
                cleaned = " ".join(v.strip().split())
                if cleaned:
                    groups[k] = cleaned

        if not intent["patterns"]:
            return 0.0, groups

        # For this project, treat patterns as "synonyms":
        # any match means the intent matches (score 1.0), otherwise 0.0.
        return (1.0 if hits > 0 else 0.0), groups

    def _choose_response(self, responses: list[str]) -> str:
        return random.choice(responses) if responses else ""

    def reply(self, message: str) -> MatchResult:
        msg = message.strip()
        if not msg:
            return MatchResult(
                intent="empty",
                score=0.0,
                groups={},
                response="Say something and I'll try to match it to a rule.",
                end_conversation=False,
            )

        scored: list[tuple[float, dict[str, str], dict[str, Any]]] = []
        for intent in self._compiled:
            score, groups = self._score_intent(msg, intent)
            scored.append((score, groups, intent))

        scored.sort(key=lambda t: t[0], reverse=True)
        best_score, best_groups, best_intent = scored[0]

        if best_score >= self.min_confidence and best_intent["responses"]:
            for k, v in best_groups.items():
                self._memory[k] = v
            response = self._choose_response(best_intent["responses"])
            fmt_vars = {**self._memory, **best_groups}
            try:
                response = response.format(**fmt_vars)
            except KeyError:
                pass
            return MatchResult(
                intent=best_intent["name"],
                score=best_score,
                groups=best_groups,
                response=response,
                end_conversation=bool(best_intent["end_conversation"]),
            )

        fallback = self.rules.get("fallback", {}) or {}
        fb_responses = list(fallback.get("responses", []))
        response = self._choose_response(fb_responses) if fb_responses else "I'm not sure."

        suggestions: list[str] = []
        for score, _groups, intent in scored[: self.max_suggestions]:
            if intent["name"] and score > 0:
                suggestions.append(intent["name"])
        if suggestions:
            response = f"{response}\n(Closest intents: {', '.join(suggestions)})"

        return MatchResult(
            intent="fallback",
            score=best_score,
            groups={},
            response=response,
            end_conversation=False,
        )


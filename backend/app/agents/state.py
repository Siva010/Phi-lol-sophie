from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage
import operator

class DebateState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    topic: str
    debate_id: str
    philosophers: list[str]  # list of philosopher IDs participating
    current_speaker: str | None
    next_speaker: str | None
    turn_count: int
    max_turns: int
    format: str # e.g. "one-on-one", "round-table"
    moderator_mode: str # e.g. "neutral", "historical_accuracy"
    error: str | None

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_community.chat_models import ChatLiteLLM
from ..state import DebateState
from ..prompts import MODERATOR_PROMPT
import os

llm = ChatLiteLLM(model="gpt-4o-mini", temperature=0.0) # Lightweight model for routing

async def moderator_node(state: DebateState):
    """
    Decides the next speaker based on the history.
    """
    if state.get("turn_count", 0) >= state.get("max_turns", 10):
        return {"next_speaker": "END"}

    # Format prompt
    sys_prompt = MODERATOR_PROMPT.format(
        topic=state["topic"],
        participants=", ".join(state["philosophers"]),
        format=state.get("format", "one-on-one"),
        moderator_mode=state.get("moderator_mode", "neutral")
    )

    # Prepare messages
    messages = [SystemMessage(content=sys_prompt)]
    # We only send a summary or last few messages to save context for moderator
    recent_history = state["messages"][-5:] if state["messages"] else []
    
    history_str = ""
    for msg in recent_history:
        if hasattr(msg, 'name') and msg.name:
             history_str += f"{msg.name}: {msg.content}\n"
        elif isinstance(msg, HumanMessage):
             history_str += f"Moderator/System: {msg.content}\n"
        else:
             history_str += f"Speaker: {msg.content}\n"

    messages.append(HumanMessage(content=f"History:\n{history_str}\n\nWho should speak next? Respond ONLY with their ID."))

    response = await llm.ainvoke(messages)
    next_speaker = response.content.strip()

    # Fallback if model hallucinates a weird ID
    if next_speaker not in state["philosophers"] and next_speaker != "END":
        # Pick next round-robin style
        if state["philosophers"]:
             idx = state["turn_count"] % len(state["philosophers"])
             next_speaker = state["philosophers"][idx]
        else:
             next_speaker = "END"

    return {"next_speaker": next_speaker}

from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
from langchain_community.chat_models import ChatLiteLLM
from ..state import DebateState
from ..prompts import PHILOSOPHER_BASE_PROMPT, HALLUCINATION_CHECK_PROMPT
from ...rag.retrieval import retrieve_for_philosopher
from ...db.database import AsyncSessionLocal
from ...db.models import Philosopher
from sqlalchemy.future import select
import json

# Note: We should ideally map specific models to specific philosophers based on complexity.
llm = ChatLiteLLM(model="gpt-4o", temperature=0.7)
validator_llm = ChatLiteLLM(model="gpt-4o-mini", temperature=0.0)

async def _get_philosopher_profile(philosopher_id: str):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Philosopher).filter(Philosopher.id == philosopher_id))
        return result.scalars().first()

async def philosopher_node(state: DebateState):
    """
    Generates the response for the current philosopher, including RAG.
    """
    speaker_id = state["next_speaker"]
    if not speaker_id or speaker_id == "END":
        return state

    # 1. Fetch philosopher profile
    profile = await _get_philosopher_profile(speaker_id)
    if not profile:
        return {"error": f"Profile not found for {speaker_id}"}

    # 2. Retrieve Context (RAG)
    # Get last message to form search query
    last_msg = state["messages"][-1].content if state["messages"] else state["topic"]
    retrieved_docs = await retrieve_for_philosopher(last_msg, speaker_id, limit=3)
    
    context_str = ""
    for doc in retrieved_docs:
        context_str += f"[{doc['title']}, {doc['document_id']}] {doc['text']}\n\n"

    if not context_str:
        context_str = "No specific writings retrieved for this exact query. Rely on your general principles."

    # 3. Format Prompt
    sys_prompt = PHILOSOPHER_BASE_PROMPT.format(
        name=profile.name,
        system_prompt=profile.system_prompt,
        personality_profile=profile.personality_profile,
        topic=state["topic"],
        format=state.get("format", "one-on-one"),
        death_year=profile.death_year,
        context=context_str
    )

    messages = [SystemMessage(content=sys_prompt)]
    # Add history
    messages.extend(state["messages"])

    # 4. Generate Response
    response = await llm.ainvoke(messages)
    generated_text = response.content

    # 5. Hallucination/Time Check
    val_prompt = HALLUCINATION_CHECK_PROMPT.format(
        name=profile.name,
        death_year=profile.death_year,
        response=generated_text,
        context=context_str
    )
    val_res = await validator_llm.ainvoke([HumanMessage(content=val_prompt)])
    
    if "VIOLATION: YES" in val_res.content:
        # Simple retry (in production, we'd feed the feedback back in)
        retry_msg = HumanMessage(content=f"Your previous response had a violation: {val_res.content}. Please rewrite staying strictly within your historical period and context.")
        messages.append(AIMessage(content=generated_text))
        messages.append(retry_msg)
        response = await llm.ainvoke(messages)
        generated_text = response.content

    # Prepare final output message
    final_msg = AIMessage(content=generated_text, name=profile.name)

    return {
        "messages": [final_msg],
        "turn_count": state.get("turn_count", 0) + 1,
        "current_speaker": speaker_id
    }

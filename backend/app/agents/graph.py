from langgraph.graph import StateGraph, END
from .state import DebateState
from .nodes.moderator import moderator_node
from .nodes.philosopher import philosopher_node

def route_next(state: DebateState):
    if state.get("next_speaker") == "END":
        return END
    return "philosopher"

# Build the Graph
builder = StateGraph(DebateState)

# Add Nodes
builder.add_node("moderator", moderator_node)
builder.add_node("philosopher", philosopher_node)

# Add Edges
builder.set_entry_point("moderator")
builder.add_conditional_edges("moderator", route_next, {"philosopher": "philosopher", END: END})
builder.add_edge("philosopher", "moderator")

# Compile
debate_graph = builder.compile()

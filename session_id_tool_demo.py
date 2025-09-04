from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END
from pydantic import BaseModel
from typing import TypedDict


# -------------------------
# Define tool input schema
# -------------------------
class UserAuthStatusInput(BaseModel):
    user_id: str


# -------------------------
# Define tool
# -------------------------
@tool(args_schema=UserAuthStatusInput)
def check_user_auth(user_id: str, config: RunnableConfig) -> str:
    """Dummy tool that logs user auth status along with session ID."""
    session_id = None
    if "configurable" in config and "session_id" in config["configurable"]:
        session_id = config["configurable"]["session_id"]
    return f"[Tool] user_id={user_id}, session_id={session_id}"


# -------------------------
# Define LangGraph state
# -------------------------
class State(TypedDict):
    messages: list


# -------------------------
# Node function that calls the tool
# -------------------------
def call_tool_node(state: State, config: RunnableConfig) -> State:
    # Call tool directly with state + config
    result = check_user_auth.invoke({"user_id": "alice"}, config=config)
    return {"messages": state["messages"] + [result]}


# -------------------------
# Build graph
# -------------------------
graph_builder = StateGraph(State)

graph_builder.add_node("tool_node", call_tool_node)
graph_builder.set_entry_point("tool_node")
graph_builder.add_edge("tool_node", END)

graph = graph_builder.compile()

# from IPython.display import Image
# Image(graph.get_graph().draw_png())
# Image(graph.get_graph().draw_mermaid_png())

# -------------------------
# Run the graph with session ID
# -------------------------
if __name__ == "__main__":
    # Initial empty state
    initial_state = {"messages": []}

    # Add session_id to config
    config = {"configurable": {"session_id": "session-123"}}

    result = graph.invoke(initial_state, config=config)
    print(result)

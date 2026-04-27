from langgraph.graph import END, StateGraph

from app.graph.nodes import GraphNodes
from app.graph.state import ChatState


def build_chat_graph(retriever, llm_client):
    nodes = GraphNodes(retriever=retriever, llm_client=llm_client)
    graph = StateGraph(ChatState)
    graph.add_node("preprocess", nodes.preprocess)
    graph.add_node("decide", nodes.decide_clarification)
    graph.add_node("clarify", nodes.clarify)
    graph.add_node("retrieve", nodes.retrieve)
    graph.add_node("generate_answer", nodes.answer)

    graph.set_entry_point("preprocess")
    graph.add_edge("preprocess", "decide")
    graph.add_conditional_edges("decide", nodes.route, {"clarify": "clarify", "retrieve": "retrieve"})
    graph.add_edge("retrieve", "generate_answer")
    graph.add_edge("clarify", END)
    graph.add_edge("generate_answer", END)

    return graph.compile()

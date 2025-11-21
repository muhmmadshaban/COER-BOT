from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict
from rag.pipeline import RAGPipeline

class GraphState(TypedDict):
    query: str
    role: str
    context: List[Dict]
    answer: str
    hallucination_score: float

def retrieve_documents(state: GraphState, rag_pipeline: RAGPipeline):
    """Retrieve relevant documents"""
    context = rag_pipeline.retrieve_context(state["query"], state["role"])
    return {"context": context}

def generate_answer(state: GraphState, rag_pipeline: RAGPipeline):
    """Generate answer using retrieved context"""
    answer = rag_pipeline.generate_response(state["query"], state["context"])
    return {"answer": answer}

def check_hallucination(state: GraphState):
    """Check for hallucinations (simplified)"""
    # This is a simplified hallucination check
    # In practice, you'd use more sophisticated methods
    score = 0.8  # Placeholder score
    return {"hallucination_score": score}

def create_rag_graph(rag_pipeline: RAGPipeline):
    """Create LangGraph workflow"""
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("retrieve", lambda state: retrieve_documents(state, rag_pipeline))
    workflow.add_node("generate", lambda state: generate_answer(state, rag_pipeline))
    workflow.add_node("check_hallucination", check_hallucination)
    
    # Add edges
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", "check_hallucination")
    workflow.add_edge("check_hallucination", END)
    
    # Set entry point
    workflow.set_entry_point("retrieve")
    
    return workflow.compile()


from rag.pipeline import rag_pipeline


def ask_rag(question: str, history: str = ""):
    answer = rag_pipeline(question, history=history)
    return answer



from .utils import ask_llama, build_context, retrieve_chunks


def rag_pipeline(question, history=""):
    matches = retrieve_chunks(question)
    context = build_context(matches)
    answer = ask_llama(question, context, history=history)
    return answer


# if __name__ == "__main__":
#     question = "What should the employees do if they observe violations of this Code of Conduct?"
#     print(rag_pipeline(question))
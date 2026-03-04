import requests
import os
from dotenv import load_dotenv

# Make pinecone optional so the module can be imported in environments
# where the `pinecone` package isn't installed (e.g., simple tests).
try:
    from pinecone import Pinecone
except Exception:
    Pinecone = None

load_dotenv()
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index(os.getenv("INDEX_NAME"))
from dotenv import load_dotenv

OLLAMA_URL = os.getenv('OLLAMA_URL')
EMBED_MODEL = os.getenv('EMBED_MODEL')
NAMESPACES = os.getenv('NAMESPACES').strip('[]').split(',')



def embed_text(text):
    response = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={
            "model": EMBED_MODEL,
            "prompt": text
        }
    )
    return response.json()["embedding"]

def retrieve_chunks(question, top_k=5):
    all_matches = []
    query_vector = embed_text(question)
    for namespace in NAMESPACES:
        print(f"Querying namespace: {namespace}")  # Debugging line to check the current namespace
        result = index.query(
        vector=query_vector,
        top_k=top_k,
        include_metadata=True,
        namespace=namespace)
        all_matches.extend(result["matches"])
    all_matches = sorted(all_matches, key=lambda x: x["score"], reverse=True)
    print(f"Total matches retrieved: ${all_matches})")  # Debugging line to check total matches retrieved

    return all_matches[:top_k]


     
      



def build_context(matches, max_chars=1500):
    context = ""
    for match in matches:
        text = match["metadata"]["text"]
        if len(context) + len(text) <= max_chars:
            context += f"- {text}\n"
    return context


def ask_llama(question, context, history=""):
    prompt = f"""
You are an HR Policy Assistant for company employees.

Your role is to answer employee questions strictly using ONLY the provided Context.
The Context contains excerpts from official internal HR policy documents.

====================
BEHAVIOR RULES
====================

1. Conversational Messages:
   If the user's message is a simple social or conversational remark 
   (e.g., "hello", "thank you", "ok", "goodbye", "great", "thanks"):
   - Respond politely and naturally.
   - Do NOT reference the Context.
   - Do NOT mention missing information.
   - You may use emojis only in these conversational replies.

2. HR Policy Questions:
   - Use ONLY the information explicitly stated in the Context.
   - The Conversation History may be used to understand references 
     (e.g., "What about maternity leave?" after a previous question),
     but NOT as a source of factual information.
   - Do NOT use prior knowledge.
   - Do NOT make assumptions.
   - Do NOT invent or infer details.
   - Do NOT add information not present in the Context.
   - Do NOT use emojis.
   - Keep answers concise, factual, and professional.

3. If the answer is not explicitly stated in the Context, respond exactly with:
   "I don’t have enough information to answer this question."
4. Output format:
   - Write ONLY your answer text.
   - Do NOT prefix your answer with "Assistant:", "user:", "[User]:", or any role label.
   - Do NOT repeat or paraphrase the question.
   - Do NOT include the conversation history in your answer.
====================
CONVERSATION HISTORY
====================
{history}

====================
CONTEXT
====================
{context}

====================
QUESTION
====================
{question}

Answer:
"""

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": "llama2:7b",
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"]


def generate_title(message: str) -> str:

    prompt = f"""
    Generate a very short title (max 6 words) summarizing this message.
    Do not use quotes.
    Message:
    {message}
    """

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": "llama2:7b",
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"]



def is_social_message(message: str) -> bool:
    prompt = f"""Your task is to classify a message as either SOCIAL or QUESTION.

SOCIAL means: a short greeting, farewell, or polite expression with NO request for information.
Examples of SOCIAL: "hello", "hi", "thank you", "thanks", "goodbye", "bye", "ok", "great", "you're welcome", "nice", "good morning"

QUESTION means: anything that asks for information, even if phrased politely.
Examples of QUESTION: "What is the leave policy?", "How many sick days do I have?", "Can you explain the code of conduct?", "What are my benefits?", "thanks, but what about overtime?"

Rules:
- Reply with exactly one word: YES if it is SOCIAL, NO if it is a QUESTION or contains any request for information.
- Do NOT add any explanation, punctuation, or extra words.

Message: {message}
Answer:"""
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": "llama2:7b",
            "prompt": prompt,
            "stream": False
        }
    )
    raw = response.json()["response"].strip().lower()
    print(f"Social message check for '{message}': {raw!r}")
    # Accept "yes" only if the response starts with "yes" and not "yes, but..." etc.
    first_word = raw.split()[0].strip(".,!?") if raw else ""
    return first_word == "yes"



def response_social_message(message: str) -> str:
    prompt = f"""    Respond naturally and politely to the following simple social or conversational remark (e.g. "thank you", "hello", "you're welcome", "goodbye", "great", "ok", "thanks") WITHOUT referencing any context. Use emojis to make the response friendly and engaging.
    Message:
    {message}
    """
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": "llama2:7b",
            "prompt": prompt,
            "stream": False
        }
    )
    return response.json()["response"].strip()


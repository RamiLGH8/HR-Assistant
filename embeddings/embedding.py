import requests
from pinecone import Pinecone

from .utils import clean_extracted_texts, extract_texts_from_pdfs, split_texts_into_chunks
from dotenv import load_dotenv
import os
# ------------------
# CONFIG
# ------------------
load_dotenv()
PINECONE_API_KEY = os.getenv('PINECONE_API_KEY')
INDEX_NAME = os.getenv('INDEX_NAME')    
OLLAMA_URL = os.getenv('OLLAMA_URL')
EMBED_MODEL = os.getenv('EMBED_MODEL')
NAMESPACES =os.getenv('NAMESPACES').strip('[]').split(', ')


# # INIT PINECONE
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(INDEX_NAME)

# index.create_namespace(name='code_of_conduct')
# index.create_namespace(name='employee_benefits_policy')
# index.create_namespace(name='hr_faq')
# index.create_namespace(name='hr_policy_manual')

# ------------------
# EMBED TEXT
# ------------------
def embed_text(text):
    response = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={
            "model": EMBED_MODEL,
            "prompt": text
        }
    )
    return response.json()["embedding"]

# # ------------------
# # INSERT INTO PINECONE
# # ------------------
def insert_chunks(chunks, namespace):
    vectors = []

    for i, chunk in enumerate(chunks):
        embedding = embed_text(chunk)

        vectors.append({
            "id": f"{namespace}_{i}",
            "values": embedding,
            "metadata": {
                "source": namespace,
                "chunk_id": i,
                "text": chunk
            }
        })

    index.upsert(vectors=vectors, namespace=namespace)





pdfs = [
    '/home/rami/projects/HR-Assistant/pdfs/Code_of_Conduct.pdf',
    '/home/rami/projects/HR-Assistant/pdfs/Employee_Benefits_Policy.pdf',
    '/home/rami/projects/HR-Assistant/pdfs/HR_FAQ.pdf', 
    '/home/rami/projects/HR-Assistant/pdfs/HR_Policy_Manual.pdf',
]

pdf_texts = extract_texts_from_pdfs(pdfs)
clean_texts = clean_extracted_texts(pdf_texts)
chunks = [split_texts_into_chunks(text) for text in clean_texts]
for namespace, chunk_list in zip(NAMESPACES, chunks):
    insert_chunks(chunk_list, namespace)
    print(f"Inserted {len(chunk_list)} chunks into namespace '{namespace}'")







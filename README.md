# 🤖 HR Assistant

An AI-powered HR Policy Chatbot that answers employee questions using a **Retrieval-Augmented Generation (RAG)** pipeline. The assistant retrieves relevant excerpts from official HR policy documents and generates accurate, grounded answers using a locally hosted LLM (Llama 2 7B via Ollama).

---

## 📋 Table of Contents

- [🧠 Overview](#overview)
- [📸 Screenshots](#screenshots)
- [🏗️ Architecture](#architecture)
- [🛠️ Tech Stack](#tech-stack)
- [📁 Project Structure](#project-structure)
- [✨ Features](#features)
- [🔌 API Endpoints](#api-endpoints)
- [🔑 Environment Variables](#environment-variables)
- [⚙️ Setup & Installation](#setup--installation)
  - [Backend](#backend)
  - [Frontend](#frontend)
  - [Embeddings Ingestion](#embeddings-ingestion)
- [🚀 Running the Application](#running-the-application)
- [📄 HR Documents](#hr-documents)

---

## 🧠 Overview

HR Assistant provides employees with a conversational interface to query internal HR policies. It uses a RAG pipeline to:

1. 🔢 Embed the user's question using a local embedding model via Ollama.
2. 🔍 Retrieve the top-k most relevant chunks from a Pinecone vector store (across multiple HR document namespaces).
3. 📝 Build a context string and pass it along with conversation history to Llama 2 7B for answer generation.
4. ⚡ Stream the response word-by-word back to the frontend.


---

## 📸 Screenshots

<p align="center">
  <img src="screenshots/Screenshot%202026-03-07%20233602.png" alt="Screenshot 1" width="800"/>
  <br/><br/>
  <img src="screenshots/Screenshot%202026-03-07%20233614.png" alt="Screenshot 2" width="800"/>
  <br/><br/>
  <img src="screenshots/Screenshot%202026-03-07%20234005.png" alt="Screenshot 3" width="800"/>
</p>

---

## 🏗️ Architecture

```
┌──────────────┐       HTTP/Streaming        ┌──────────────────────┐
│   Next.js    │ ◄──────────────────────────► │   FastAPI Backend     │
│  Frontend    │                              │   (Python)           │
└──────────────┘                              └─────────┬────────────┘
                                                        │
                              ┌─────────────────────────┤
                              │                         │
                    ┌─────────▼──────────┐   ┌──────────▼──────────┐
                    │   RAG Pipeline     │   │   PostgreSQL (Neon)  │
                    │  ┌──────────────┐  │   │  Users, Conversations│
                    │  │  Pinecone    │  │   │  Messages            │
                    │  │ Vector Store │  │   └─────────────────────┘
                    │  └──────────────┘  │
                    │  ┌──────────────┐  │
                    │  │  Ollama LLM  │  │
                    │  │ Llama 2 7B   │  │
                    │  └──────────────┘  │
                    └────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer          | Technology                                      |
|----------------|-------------------------------------------------|
| Frontend       | Next.js 16, React 19, TypeScript, Tailwind CSS  |
| Backend        | FastAPI, Python                                 |
| Database       | PostgreSQL via Neon (SQLAlchemy ORM)            |
| Vector Store   | Pinecone                                        |
| LLM            | Llama 2 7B (served locally via Ollama)          |
| Embeddings     | Ollama embedding model (configurable)           |
| Authentication | JWT (python-jose), bcrypt password hashing      |
| PDF Parsing    | pypdf                                           |

---

## 📁 Project Structure

```
HR-Assistant/
├── api/                        # FastAPI backend
│   ├── main.py                 # App entry point, CORS, router registration
│   ├── rag_service.py          # Bridge between API and RAG pipeline
│   ├── auth/
│   │   └── auth.py             # JWT creation/verification, password hashing
│   ├── crud/
│   │   ├── users.py            # User DB operations
│   │   ├── conversations.py    # Conversation DB operations
│   │   └── messages.py         # Message DB operations
│   ├── db/
│   │   ├── db_connection.py    # SQLAlchemy engine, session, Base
│   │   └── db_tables.py        # Creates all DB tables on startup
│   ├── models/
│   │   ├── user.py             # User ORM model
│   │   ├── conversation.py     # Conversation ORM model
│   │   └── message.py          # Message ORM model
│   ├── routes/
│   │   ├── user_routes.py      # /register, /login, /me endpoints
│   │   ├── conversation_routes.py  # Conversation CRUD endpoints
│   │   └── message_routes.py   # /message endpoint with streaming
│   └── schemas/
│       ├── auth_schema.py      # Pydantic schemas for auth
│       ├── conversation_schema.py
│       └── message_schema.py
│
├── rag/                        # RAG pipeline
│   ├── pipeline.py             # Main pipeline: retrieve → build context → ask LLM
│   └── utils.py                # embed_text, retrieve_chunks, build_context,
│                               # ask_llama, generate_title, is_social_message,
│                               # response_social_message
│
├── embeddings/                 # One-time PDF ingestion scripts
│   ├── embedding.py            # Reads PDFs, embeds chunks, upserts to Pinecone
│   └── utils.py                # extract_texts_from_pdfs, clean_extracted_texts,
│                               # split_texts_into_chunks
│
├── pdfs/                       # Source HR policy PDF documents
│   ├── Code_of_Conduct.pdf
│   ├── Employee_Benefits_Policy.pdf
│   ├── HR_FAQ.pdf
│   └── HR_Policy_Manual.pdf
│
├── frontend/                   # Next.js frontend
│   ├── app/
│   │   ├── page.tsx            # Root redirect (to /chat or /login)
│   │   ├── layout.tsx          # Root layout with AuthProvider
│   │   ├── chat/               # Main chat interface
│   │   ├── login/              # Login page
│   │   └── register/           # Registration page
│   ├── components/
│   │   ├── ChatShell.tsx       # Main chat shell layout
│   │   ├── ChatWindow.tsx      # Message display area
│   │   ├── ChatInput.tsx       # Message input bar
│   │   └── Sidebar.tsx         # Conversation list sidebar
│   ├── contexts/
│   │   └── AuthContext.tsx     # Auth state management (token, user)
│   └── lib/
│       └── api.ts              # API call helpers
│
└── hr/                         # Python virtual environment
```

---

## ✨ Features

- 🔐 **User Authentication** — Register and login with email/password. JWT-based session management.
- 💬 **Multi-turn Conversations** — Conversation history is retrieved from the database and passed to the LLM for context-aware answers.
- 🔍 **RAG Pipeline** — Queries all Pinecone namespaces in parallel, ranks results by similarity score, and builds a bounded context window.
- ⚡ **Streaming Responses** — The backend streams the LLM response word-by-word to the frontend for a real-time chat experience.
- 🤝 **Social Message Detection** — Classifies messages as social (greetings, thanks) or HR questions. Social messages bypass the RAG pipeline and receive a friendly direct reply.
- 🏷️ **Auto Title Generation** — When a new conversation starts, Llama 2 generates a short descriptive title from the first message.
- 🗂️ **Conversation Management** — Users can list, view, and delete their conversations.
- 🗄️ **Multi-namespace Retrieval** — Embeddings are organized in separate Pinecone namespaces per HR document for clean separation and broader retrieval.

---

## 🔌 API Endpoints

### 🔐 Authentication

| Method | Endpoint    | Description              | Auth Required |
|--------|-------------|--------------------------|---------------|
| POST   | `/register` | Create a new user account | No            |
| POST   | `/login`    | Login and receive JWT token | No          |

### 💬 Messaging

| Method | Endpoint   | Description                                         | Auth Required |
|--------|------------|-----------------------------------------------------|---------------|
| POST   | `/message` | Send a message; streams the assistant's response    | Yes           |

**Request body:**
```json
{
  "content": "What is the leave policy?",
  "conversation_id": "optional-uuid"
}
```

**Response:** `text/plain` streaming response. The `X-Conversation-Id` header contains the conversation ID.

### 🗂️ Conversations

| Method | Endpoint                                    | Description                         | Auth Required |
|--------|---------------------------------------------|-------------------------------------|---------------|
| GET    | `/conversations`                            | List all conversations for the user | Yes           |
| GET    | `/conversations/{conversation_id}/messages` | Get all messages in a conversation  | Yes           |
| POST   | `/conv`                                     | Manually create a conversation      | Yes           |
| DELETE | `/conversations/{conversation_id}`          | Delete a conversation               | Yes           |

---

## 🔑 Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
INDEX_NAME=your_pinecone_index_name
NAMESPACES=[code_of_conduct, employee_benefits_policy, hr_faq, hr_policy_manual]

# Ollama (local LLM server)
OLLAMA_URL=http://localhost:11434
EMBED_MODEL=your_embedding_model_name   # e.g. nomic-embed-text

# PostgreSQL (Neon or any Postgres instance)
NEON_DB_URL=postgresql://user:password@host/dbname

# JWT Auth
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

---

## ⚙️ Setup & Installation

### 📦 Prerequisites

- 🐍 Python 3.12+
- 🟩 Node.js 18+
- 🦙 [Ollama](https://ollama.com/) installed and running locally
- 🌲 A [Pinecone](https://www.pinecone.io/) account and index
- 🐘 A PostgreSQL database (e.g. [Neon](https://neon.tech/))

---

### 🐍 Backend

```bash
# Clone the repository
git clone <repo-url>
cd HR-Assistant

# Create and activate virtual environment
python3 -m venv hr
source hr/bin/activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-jose passlib bcrypt \
            pinecone-client requests python-dotenv pypdf

# Create .env file (see Environment Variables section above)

# Initialize the database tables
python -m api.db.db_tables

# Start the backend server
uvicorn api.main:app --reload --port 8000
```

---

### 🎨 Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`.

---

### 📥 Embeddings Ingestion

> ⚠️ **Run this once** to process the HR PDF documents and populate the Pinecone vector store.

```bash
# From the project root with the virtual environment activated
source hr/bin/activate

python -m embeddings.embedding
```

This will:
1. 📄 Extract text from all PDFs in the `pdfs/` directory.
2. 🧹 Clean and chunk the text.
3. 🔢 Generate embeddings using the Ollama embedding model.
4. 📤 Upsert all vectors into Pinecone under their respective namespaces.

---

## 🚀 Running the Application

1. 🦙 Start Ollama and ensure the required models are pulled:
   ```bash
   ollama pull llama2:7b
   ollama pull <your-embed-model>   # e.g. ollama pull nomic-embed-text
   ```

2. ⚙️ Start the FastAPI backend:
   ```bash
   source hr/bin/activate
   uvicorn api.main:app --reload --port 8000
   ```

3. 🎨 Start the Next.js frontend:
   ```bash
   cd frontend
   npm run dev
   ```

4. 🌐 Navigate to `http://localhost:3000`, register an account, and start chatting!

---

## 📄 HR Documents

The assistant's knowledge base is built from the following HR policy documents located in the `pdfs/` directory:

| Document                    | Pinecone Namespace          |
|-----------------------------|-----------------------------|
| Code of Conduct             | `code_of_conduct`           |
| Employee Benefits Policy    | `employee_benefits_policy`  |
| HR FAQ                      | `hr_faq`                    |
| HR Policy Manual            | `hr_policy_manual`          |

Each document is stored in its own Pinecone namespace. During retrieval, all namespaces are queried and results are merged and re-ranked by similarity score before being passed to the LLM.

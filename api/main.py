from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.message_routes import router as messages_router
from api.routes.user_routes import router as user_router
from api.routes.conversation_routes import router as conversation_router

app = FastAPI(title="RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Conversation-Id"],
)

app.include_router(messages_router)
app.include_router(user_router)
app.include_router(conversation_router)

@app.get("/")
def health():
    return 'RAG API is running!'



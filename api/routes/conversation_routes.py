import sys, os

from api.crud.conversations import create_conversation, get_user_conversations, delete_conversation, get_conversation
from api.crud.messages import get_conversation_messages
from api.routes.user_routes import get_current_user
from api.schemas.conversation_schema import ConversationCreate
# Ensure the project root is on sys.path so absolute imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.db_connection import get_db

router = APIRouter()

get_db = get_db

@router.post("/conv")
def create_conv(conv: ConversationCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    try:
        return create_conversation(db, current_user.id, conv.title)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations")
def list_conversations(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    try:
        convs = get_user_conversations(db, current_user.id)
        return [
            {"id": str(c.id), "title": c.title, "created_at": str(c.created_at)}
            for c in convs
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations/{conversation_id}/messages")
def list_messages(conversation_id: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    try:
        conv = get_conversation(db, conversation_id)
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        if str(conv.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Not authorized")
        msgs = get_conversation_messages(db, conversation_id)
        return [
            {"id": str(m.id), "role": m.role, "content": m.content, "created_at": str(m.created_at)}
            for m in msgs
        ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/conversations/{conversation_id}")
def remove_conversation(conversation_id: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    try:
        conv = get_conversation(db, conversation_id)
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        if str(conv.user_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Not authorized")
        delete_conversation(db, conversation_id)
        return {"message": "Deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

    



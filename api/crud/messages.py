import sys, os
# Ensure the project root is on sys.path so absolute imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sqlalchemy.orm import Session
from models.message import Message
import uuid


def create_message(
    db: Session,
    conversation_id: uuid.UUID,
    role: str,
    content: str
):
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_conversation_messages(
    db: Session,
    conversation_id: uuid.UUID
):
    return db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at).all()


def delete_message(db: Session, message_id: uuid.UUID):
    message = db.query(Message).filter(
        Message.id == message_id
    ).first()
    if message:
        db.delete(message)
        db.commit()
    return message


def get_recent_messages(db, conversation_id: str, limit: int = 10):
    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
        .all()
    )

    return messages[::-1]


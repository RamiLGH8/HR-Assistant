from sqlalchemy.orm import Session
from models.conversation import Conversation
import uuid


def create_conversation(db: Session, user_id: uuid.UUID, title: str ):
    conversation = Conversation(
        user_id=user_id,
        title=title,    
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_conversation(db: Session, conversation_id: uuid.UUID):
    return db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()


def get_user_conversations(db: Session, user_id: uuid.UUID):
    return db.query(Conversation).filter(
        Conversation.user_id == user_id
    ).all()


def delete_conversation(db: Session, conversation_id: uuid.UUID):
    conversation = get_conversation(db, conversation_id)
    if conversation:
        db.delete(conversation)
        db.commit()
    return conversation

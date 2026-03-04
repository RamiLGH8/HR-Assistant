from pydantic import BaseModel
import uuid

class ConversationCreate(BaseModel):
    title: str



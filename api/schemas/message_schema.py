from pydantic import BaseModel

class MessageCreate(BaseModel):
    conversation_id: str | None = None
    content: str

class MessageResponse(BaseModel):
    conversation_id: str= None
    content: str 

    class Config:
        orm_mode = True
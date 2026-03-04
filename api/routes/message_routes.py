import sys, os
import time

from fastapi.responses import StreamingResponse

from api.crud.messages import create_message
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from requests import Session
from api.crud.conversations import create_conversation, get_conversation
from api.crud.messages import get_recent_messages
from api.db.db_connection import get_db
from api.rag_service import ask_rag
from api.routes.user_routes import get_current_user
from api.schemas.message_schema import MessageCreate
from rag.utils import generate_title, is_social_message, response_social_message

router = APIRouter()
@router.post("/message")
def send_message(
    message: MessageCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:


        # 🔹 Create or get conversation
        if not message.conversation_id:
            title = generate_title(message.content)
            conversation = create_conversation(
                db=db,
                user_id=current_user.id,
                title=title
            )
        else:
            conversation = get_conversation(db, message.conversation_id)

            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")

            if conversation.user_id != current_user.id:
                raise HTTPException(status_code=403, detail="Not authorized")

        # 🔹 Save user message
        create_message(
            db=db,
            conversation_id=conversation.id,
            role="user",
            content=message.content
        )

        # 🔥 Streaming generator
        def stream_response():

            collected_text = ""

            if is_social_message(message.content):
                response = response_social_message(message.content)
            else:
                recent = get_recent_messages(db, conversation.id)
                history = "".join(
                    f"[{'User' if m.role == 'user' else 'Assistant'}]: {m.content}\n"
                    for m in recent
                )
                response = ask_rag(message.content, history=history)

            # Simulate token streaming
            for word in response.split():
                collected_text += word + " "
                yield word + " "
                time.sleep(0.1)

            # 🔹 Save assistant message AFTER full generation
            create_message(
                db=db,
                conversation_id=conversation.id,
                role="assistant",
                content=collected_text
            )

        return StreamingResponse(
            stream_response(),
            media_type="text/plain",
            headers={
                "X-Conversation-Id": str(conversation.id),
                "Access-Control-Expose-Headers": "X-Conversation-Id",
            },
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

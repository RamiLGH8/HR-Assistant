import sys, os
# Ensure the project root is on sys.path so absolute imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from db.db_connection import Base, engine

# Import all models so they register their tables on Base.metadata
from models.user import User
from models.conversation import Conversation
from models.message import Message

Base.metadata.create_all(engine)




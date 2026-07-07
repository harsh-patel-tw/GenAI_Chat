from app.schemas import Session, Message

session_store: list[Session] = []
chat_store: dict[int, list[Message]] = {}

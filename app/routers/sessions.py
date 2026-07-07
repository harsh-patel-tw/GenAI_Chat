from fastapi import APIRouter, HTTPException
from starlette import status
from app.schemas import SessionBase, Session, Message, UserType
from app.data import session_store, chat_store

router = APIRouter()


@router.post("/")
async def generate_session(create_session: SessionBase):
    if not create_session.session_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username")
    normalize_input = "".join(create_session.session_user.casefold().strip().split())
    session = Session(session_id=len(session_store) + 1, session_user=normalize_input)
    session_store.append(session)
    return session


@router.post("/{session_id}/messages", status_code=status.HTTP_201_CREATED)
async def send_message(session_id: int, message: Message):
    id_exists = any(item.session_id == session_id for item in session_store)

    if not id_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    chat_store.setdefault(session_id, []).append(message)

    return chat_store


@router.get("/{session_id}/messages")
async def get_messages(session_id: int, role: UserType | None = None):
    id_exists = any(item.session_id == session_id for item in session_store)
    if not id_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    if role is not None and role not in chat_store.get(session_id, []):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="chat not found for role")

    chats = chat_store.get(session_id, [])

    if role is not None and chats:
        return [msg for msg in chats if msg.role == role]

    if not chats:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chats not found")

    return chats

from datetime import datetime
from pydantic import BaseModel, Field


class SessionBase(BaseModel):
    session_user: str = Field(min_length=4, max_length=200)


class SessionCreate(SessionBase):
    created_at: str = datetime.now()

class Session(SessionCreate):
    session_id: int
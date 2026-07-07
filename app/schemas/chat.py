from typing import Literal
from pydantic import BaseModel, Field
from enum import Enum


class Message(BaseModel):
    role: UserType
    content: str


class UserType(Enum):
    USER = "user"
    ASSISTANT = "assistant"

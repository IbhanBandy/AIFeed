from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

class ContentType(str, Enum):
    STORY = "story"
    POEM = "poem"
    ART = "art"

class UserSignup(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    id: str
    username: str
    email: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Token(BaseModel):
    access_token: str
    token_type: str
    user: User

class CreateContentRequest(BaseModel):
    content_type: ContentType
    prompt: str
    theme: str

class Creation(BaseModel):
    id: str
    user_id: str
    username: str
    type: ContentType
    prompt: str
    theme: str
    content: str
    likes: List[str] = []
    like_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

class CreationResponse(BaseModel):
    success: bool
    creation: Optional[Creation] = None
    message: Optional[str] = None

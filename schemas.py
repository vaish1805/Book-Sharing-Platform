from pydantic import BaseModel
from datetime import datetime


# -------------------- USER SCHEMAS --------------------
class UserCreate(BaseModel):
    name: str
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True  


# -------------------- BOOK SCHEMAS --------------------
class BookCreate(BaseModel):
    title: str
    author: str
    category: str


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    category: str
    available: bool

    class Config:
        from_attributes = True


# -------------------- BORROW REQUEST SCHEMAS --------------------
class BorrowRequestCreate(BaseModel):
    book_id: int


class ApproveRequest(BaseModel):
    request_id: int


class ReturnRequest(BaseModel):   
    request_id: int

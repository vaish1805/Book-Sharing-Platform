from datetime import datetime, timedelta
from fastapi import HTTPException
from sqlalchemy.orm import Session
import models

def create_borrow_request(db: Session, book_id: int, requester_id: int):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if not book.available:
        raise HTTPException(status_code=400, detail="Book not available")
    if book.owner_id == requester_id:
        raise HTTPException(status_code=400, detail="You cannot borrow your own book")

    existing = db.query(models.BorrowRequest).filter(
        models.BorrowRequest.book_id == book_id,
        models.BorrowRequest.status.in_(["pending", "approved"])
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Book already requested or approved")

    borrow_request = models.BorrowRequest(
        book_id=book_id,
        requester_id=requester_id,
        owner_id=book.owner_id,
        status="pending",
        requested_at=datetime.utcnow()
    )
    db.add(borrow_request)
    db.commit()
    db.refresh(borrow_request)
    return borrow_request

def approve_request(db: Session, request_id: int, owner_id: int):
    request = db.query(models.BorrowRequest).filter(models.BorrowRequest.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    if request.status != "pending":
        raise HTTPException(status_code=400, detail="Request already processed")

    request.status = "approved"
    request.approved_at = datetime.utcnow()
    request.due_date = datetime.utcnow() + timedelta(days=7)
    request.book.available = False
    db.commit()
    return request

def return_request(db: Session, request_id: int, user_id: int):
    request = db.query(models.BorrowRequest).filter(models.BorrowRequest.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Borrow request not found")
    if request.status != "approved":
        raise HTTPException(status_code=400, detail="Request not in approved state")

    request.status = "returned"
    request.returned_at = datetime.utcnow()
    request.book.available = True
    db.commit()
    return request

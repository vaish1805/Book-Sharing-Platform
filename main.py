from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime, timedelta 
import models, database, auth, borrow

app = FastAPI()
models.Base.metadata.create_all(bind=database.engine)

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


# ---------------- DB Dependency ----------------
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------- HOME ----------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# ---------------- REGISTER ----------------
@app.get("/register", response_class=HTMLResponse)
def get_register(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@app.post("/register")
def post_register(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    db: Session = Depends(get_db)
):
    existing = db.query(models.User).filter(models.User.email == email).first()
    if existing:
        return templates.TemplateResponse("register.html", {"request": request, "error": "Email already registered"})

    hashed_pw = auth.hash_password(password)
    new_user = models.User(name=name, email=email, password_hash=hashed_pw, role=role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return RedirectResponse(url="/login", status_code=303)
# ---------------- LOGIN/LOGOUT ----------------
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.email == username).first()
    if not user or not auth.verify_password(password, user.password_hash):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})

    response = RedirectResponse(url="/books" if user.role == "user" else "/owner/dashboard", status_code=303)
    response.set_cookie("user_id", str(user.id))
    response.set_cookie("role", user.role)
    return response


@app.get("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("user_id")
    response.delete_cookie("role")
    return response


# ---------------- USER SIDE ----------------
@app.get("/books", response_class=HTMLResponse)
def user_books(request: Request, db: Session = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    role = request.cookies.get("role")

    if not user_id or role != "user":
        return RedirectResponse(url="/login", status_code=303)

    books = db.query(models.Book).filter(models.Book.available == True).all()
    message = request.query_params.get("message", None)
    return templates.TemplateResponse("books.html", {"request": request, "books": books, "message": message})


@app.post("/borrow")
def borrow_book(request: Request, book_id: int = Form(...), db: Session = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    role = request.cookies.get("role")

    if not user_id or role != "user":
        return RedirectResponse(url="/login", status_code=303)

    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    
    new_req = models.BorrowRequest(
        book_id=book.id,
        requester_id=int(user_id),
        owner_id=book.owner_id,
        status="Pending",
        requested_at=datetime.utcnow() 
    )
    db.add(new_req)
    db.commit()
    db.refresh(new_req)

    message = "Borrow request sent. Waiting for owner approval."
    return RedirectResponse(url=f"/books?message={message}", status_code=303)


# ---------------- OWNER SIDE ----------------
@app.get("/owner/dashboard", response_class=HTMLResponse)
def owner_dashboard(request: Request, db: Session = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    role = request.cookies.get("role")

    if not user_id or role != "owner":
        return RedirectResponse(url="/login", status_code=303)

    owner_id = int(user_id)
    
    
    books = db.query(models.Book).filter(
        models.Book.owner_id == owner_id
    ).all()
    
    
    requests = db.query(models.BorrowRequest).filter(
        models.BorrowRequest.owner_id == owner_id
    ).all()
    
    return templates.TemplateResponse(
        "owner_dashboard.html", 
        {"request": request, "requests": requests, "books": books}
    )


@app.post("/owner/approve")
def approve_request(request: Request, request_id: int = Form(...), db: Session = Depends(get_db)):
    
    if request.cookies.get("role") != "owner":
        raise HTTPException(status_code=403, detail="Not authorized")
        
    req = db.query(models.BorrowRequest).filter(models.BorrowRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    
    req.status = "Approved"
    req.approved_at = datetime.utcnow()
    req.due_date = datetime.utcnow() + timedelta(days=7) 
    
    book = db.query(models.Book).filter(models.Book.id == req.book_id).first()
    if book:
        book.available = False
    db.commit()
    return RedirectResponse(url="/owner/dashboard", status_code=303)


# ---------------- OWNER SIDE - Add Book (Added in previous step) ----------------
@app.post("/owner/books")
def add_book(
    request: Request,
    title: str = Form(...),
    author: str = Form(...),
    category: str = Form(...),
    db: Session = Depends(get_db)
):
    user_id = request.cookies.get("user_id")
    role = request.cookies.get("role")

    
    if not user_id or role != "owner":
        return RedirectResponse(url="/login", status_code=303)

    
    new_book = models.Book(
        title=title,
        author=author,
        category=category,
        owner_id=int(user_id),  
        available=True 
    )
    
    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    
    return RedirectResponse(url="/owner/dashboard", status_code=303)

# ---------------- OWNER SIDE - Return Book (Added in previous step) ----------------
@app.post("/owner/return")
def return_request(request: Request, request_id: int = Form(...), db: Session = Depends(get_db)):
    
    if request.cookies.get("role") != "owner":
        raise HTTPException(status_code=403, detail="Not authorized")
        
    req = db.query(models.BorrowRequest).filter(models.BorrowRequest.id == request_id).first()
    
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    
        return RedirectResponse(url="/owner/dashboard", status_code=303)

    
    req.status = "Returned"
    req.returned_at = datetime.utcnow() 
    
    book = db.query(models.Book).filter(models.Book.id == req.book_id).first()
    if book:
        book.available = True  
        
    db.commit()
    return RedirectResponse(url="/owner/dashboard", status_code=303)


# ---------------- USER HISTORY ----------------
@app.get("/my_history", response_class=HTMLResponse)
def user_history(request: Request, db: Session = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    role = request.cookies.get("role")

    if not user_id or role != "user":
        return RedirectResponse(url="/login", status_code=303)

    user_requests = db.query(models.BorrowRequest).filter(
        models.BorrowRequest.requester_id == int(user_id) 
    ).all()

    
    return templates.TemplateResponse("user_history.html", {"request": request, "requests": user_requests})
    
from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

try:
    db.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))   
    db.execute(text("TRUNCATE TABLE borrow_requests"))
    db.execute(text("TRUNCATE TABLE books"))
    db.execute(text("TRUNCATE TABLE users"))
    db.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))   
    db.commit()
    print("All tables truncated successfully")
finally:
    db.close()


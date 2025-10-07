from database import Base, engine
import models

print("📦 Dropping old tables...")
Base.metadata.drop_all(bind=engine)

print("Creating new tables with updated schema...")
Base.metadata.create_all(bind=engine)

print("Done! Your database is ready.")

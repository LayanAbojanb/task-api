"""Seed example tasks into the selected database; idempotent by title."""
from sqlalchemy import select
from app.database import Base, SessionLocal, engine
from app.models import Task

SAMPLE_TITLES = ["Prepare CI workflow", "Review pull request", "Build Docker image"]

def main():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        existing = set(db.scalars(select(Task.title)).all())
        for title in SAMPLE_TITLES:
            if title not in existing:
                db.add(Task(title=title))
        db.commit()
    print("Seed complete")

if __name__ == "__main__":
    main()

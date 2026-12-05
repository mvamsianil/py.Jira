from app.database.session import SessionLocal
from app.database.models import IssueType, IssueStatus, Priority


ISSUE_TYPES = [
    ("Bug", "A defect or unexpected behaviour"),
    ("Story", "A user-facing feature or requirement"),
    ("Task", "A general unit of work"),
    ("Epic", "A large body of work containing multiple issues"),
]

ISSUE_STATUSES = [
    ("To Do", "todo"),
    ("In Progress", "in_progress"),
    ("In Review", "in_progress"),
    ("Done", "done"),
]

PRIORITIES = [
    ("Highest", 1),
    ("High", 2),
    ("Medium", 3),
    ("Low", 4),
    ("Lowest", 5),
]


def seed_reference_data():
    db = SessionLocal()

    try:
        for name, description in ISSUE_TYPES:
            exists = db.query(IssueType).filter_by(name=name).first()
            if not exists:
                db.add(IssueType(name=name, description=description))

        for name, category in ISSUE_STATUSES:
            exists = db.query(IssueStatus).filter_by(name=name).first()
            if not exists:
                db.add(IssueStatus(name=name, category=category))

        for name, rank in PRIORITIES:
            exists = db.query(Priority).filter_by(name=name).first()
            if not exists:
                db.add(Priority(name=name, rank=rank))

        db.commit()
        print("Reference data seeded successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_reference_data()

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.security import get_password_hash
from app.core.database import Base, engine
from app.models.user import User
from sqlalchemy.orm import Session


def init_database():
    """
    Initialize the database by creating all tables defined in the models.
    """
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)

    # Create a new session to interact with the database
    session = Session(engine)

    # Create an admin user by default if it doesn't exist
    admin = User(
        email="admin@example.com",
        username="admin",
        hashed_password=get_password_hash("Admin123!"),
        full_name="Administrator",
        is_active=True,
        is_admin=True
    )

    # Create a regular user by default if it doesn't exist
    user = User(
        email="user@example.com",
        username="user",
        hashed_password=get_password_hash("User123!"),
        full_name="Regular User",
        is_active=True,
        is_admin=False
    )

    # add the users to the session and commit to the database
    session.add(admin)
    session.add(user)

    try:
        session.commit()
        print("Database initialized successfully !")
        print("Admin: admin / Admin123!")
        print("User: user / User123!")
    except Exception as e:
        session.rollback()
        print(f"Error initializing database: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    init_database()
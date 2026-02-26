from sqlalchemy import text
from app.db.database import engine, Base
# Import all models so SQLAlchemy registers them before create_all
from app.models.user import User  # noqa: F401
from app.models.deck import Deck  # noqa: F401
from app.models.card import Card, StudyProgress  # noqa: F401


def init_db():
    # Advisory lock prevents race condition when both backend instances
    # start simultaneously and try to CREATE TABLE at the same time.
    with engine.begin() as conn:
        conn.execute(text("SELECT pg_advisory_xact_lock(1234567890)"))
        Base.metadata.create_all(bind=conn)

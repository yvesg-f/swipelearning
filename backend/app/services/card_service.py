from sqlalchemy.orm import Session
from app.models.card import Card, StudyProgress


def get_deck_stats(db: Session, deck_id: int, user_id: int) -> dict:
    """Returns total cards and how many the user has marked as known."""
    total = db.query(Card).filter(Card.deck_id == deck_id).count()
    known = (
        db.query(StudyProgress)
        .join(Card)
        .filter(
            Card.deck_id == deck_id,
            StudyProgress.user_id == user_id,
            StudyProgress.known == True,  # noqa: E712
        )
        .count()
    )
    return {"total": total, "known": known, "unknown": total - known}

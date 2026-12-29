from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import ScheduleEvent, User
from app.schemas.schemas import ScheduleCreate, ScheduleUpdate

router = APIRouter(prefix="/api/schedule", tags=["Schedule"])


@router.get("")
def list_events(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    events = (
        db.query(ScheduleEvent)
        .filter(ScheduleEvent.user_id == current_user.id)
        .order_by(ScheduleEvent.event_date.asc())
        .all()
    )
    return {"events": events}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_event(
    payload: ScheduleCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = ScheduleEvent(**payload.model_dump(), user_id=current_user.id)
    db.add(event)
    db.commit()
    db.refresh(event)
    return {"event": event}


@router.put("/{event_id}")
def update_event(
    event_id: int,
    payload: ScheduleUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = (
        db.query(ScheduleEvent)
        .filter(ScheduleEvent.id == event_id, ScheduleEvent.user_id == current_user.id)
        .first()
    )
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(event, field, value)
    db.commit()
    db.refresh(event)
    return {"event": event}


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = (
        db.query(ScheduleEvent)
        .filter(ScheduleEvent.id == event_id, ScheduleEvent.user_id == current_user.id)
        .first()
    )
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    db.delete(event)
    db.commit()
    return {"message": "Event deleted"}

from fastapi import FastAPI, HTTPException, Depends
from database import create_tables, get_session
from models import Event, EventCreate
from sqlmodel import Session, select


def get_event_or_404(event_id: int, session: Session = Depends(get_session)):
    event = session.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

app = FastAPI()
create_tables()

@app.get("/")
def hello():
    return {"message": "hello"}

@app.get("/events")
def list_events(city: str | None = None, has_seats: bool | None = None, session: Session = Depends(get_session)):
    query = select(Event)
    if city is not None:
        query = query.where(Event.city == city)
    if has_seats is not None:
        if has_seats:
            query = query.where(Event.capacity > Event.booked)
        else:
            query = query.where(Event.booked >= Event.capacity)
    return session.exec(query).all()

@app.get("/events/{event_id}")
def get_event(event: Event = Depends(get_event_or_404)):
    return event


@app.post("/events", status_code=201)
def create_event(e: EventCreate, session: Session = Depends(get_session)):
    new_event = Event.model_validate(e)
    session.add(new_event)
    session.commit()
    session.refresh(new_event)
    return new_event

@app.delete("/events/{event_id}", status_code=204)
def delete_event(event: Event = Depends(get_event_or_404), session: Session = Depends(get_session)):
    if event.booked > 0:
        raise HTTPException(status_code=400, detail="Event has bookings")
    session.delete(event)
    session.commit()
    return
    
    
@app.post("/events/{event_id}/book")
def book_event(event: Event = Depends(get_event_or_404), session: Session = Depends(get_session)):
    if event.booked >= event.capacity:
        raise HTTPException(status_code=400, detail="Event is full")
    event.booked += 1
    session.add(event)
    session.commit()
    session.refresh(event)
    return event

@app.post("/events/{event_id}/cancel")
def cancel_booking(event: Event = Depends(get_event_or_404), session: Session = Depends(get_session)):
    if event.booked == 0:
        raise HTTPException(status_code=400, detail="No bookings to cancel")
    event.booked -= 1
    session.add(event)
    session.commit()
    session.refresh(event)
    return event
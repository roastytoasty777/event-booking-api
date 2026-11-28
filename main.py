from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

class Event(BaseModel):
    title: str
    city: str
    capacity: int = Field(gt=0)

events = [
    {"id": 1, "title": "Python Meetup", "city": "Tunis", "capacity": 3, "booked": 3},
    {"id": 2, "title": "AI Conference", "city": "Sousse", "capacity": 100, "booked": 10},
]

def look_event(event_id: int):
    for e in events:
        if e["id"] == event_id:
            return e
    raise HTTPException(status_code=404, detail="Event not found")

app = FastAPI()


@app.get("/")
def hello():
    return {"message": "hello"}

@app.get("/events")
def list_events(city: str | None = None, has_seats: bool | None = None):
    res = events
    if city is not None:
        res = [e for e in res if city == e["city"]]
    if has_seats is not None:
        res = [e for e in res if has_seats == (e["capacity"] - e["booked"] > 0)]
    return res

@app.get("/events/{event_id}")
def get_event(event_id: int):
    return look_event(event_id)

@app.post("/events", status_code=201)
def create_event(e: Event):
    new_id = events[-1]["id"] + 1 if events else 1
    new_event = {**e.model_dump(), "booked": 0, "id": new_id}
    events.append(new_event)
    return new_event

@app.delete("/events/{event_id}", status_code=204)
def delete_event(event_id: int):
    e = look_event(event_id)
    if e["booked"] > 0 :
        raise HTTPException(status_code=400, detail="Event has bookings")
    events.remove(e)
    return

@app.post("/events/{event_id}/book")
def book_event(event_id: int):
    e = look_event(event_id)
    if e["booked"] == e["capacity"]:
        raise HTTPException(status_code=400, detail="Event is full")
    e["booked"] += 1
    return e

@app.post("/events/{event_id}/cancel")
def cancel_booking(event_id: int):
    e = look_event(event_id)
    if e["booked"] == 0:
        raise HTTPException(status_code=400, detail="No bookings to cancel")
    e["booked"] -= 1
    return e
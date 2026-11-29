from sqlmodel import SQLModel, Field

class Event(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    city: str
    capacity: int
    booked: int=0

class EventCreate(SQLModel):
    title: str
    city: str
    capacity: int = Field(gt=0)
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101",
        "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102",
        "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103",
        "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {"id": 1, "room_id": 1, "class_name": "Python Basic",
        "student_count": 25, "date": "2026-07-01", "slot": "MORNING"}
]


class Room(BaseModel):
    id: int
    code: str
    name: str
    capacity: int
    status: str


class Booking(BaseModel):
    room_id: int
    class_name: str
    student_count: int
    date: str
    slot: str


@app.get("/rooms")
def get_rooms(keyword: str = None, status: str = None, min_capacity: int = None):
    result = rooms
    if keyword:
        result = [r for r in result if keyword.lower(
        ) in r["code"].lower() or keyword.lower() in r["name"].lower()]
    if status:
        result = [r for r in result if r["status"] == status]
    if min_capacity is not None:
        result = [r for r in result if r["capacity"] >= min_capacity]
    return result


@app.post("/rooms")
def add_room(room: Room):
    if room.name == "":
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if room.capacity <= 0:
        raise HTTPException(status_code=400, detail="Capacity must be > 0")
    if room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    for r in rooms:
        if r["code"] == room.code:
            raise HTTPException(status_code=400, detail="Code already exists")
    rooms.append(room.model_dump())
    return room


@app.get("/rooms/{room_id}")
def get_room(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            return r
    raise HTTPException(status_code=404, detail="Room not found")


@app.put("/rooms/{room_id}")
def update_room(room_id: int, room: Room):
    for i in range(len(rooms)):
        if rooms[i]["id"] == room_id:
            if room.name == "":
                raise HTTPException(
                    status_code=400, detail="Name cannot be empty")
            rooms[i] = room.model_dump()
            return rooms[i]
    raise HTTPException(status_code=404, detail="Room not found")


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    for i in range(len(rooms)):
        if rooms[i]["id"] == room_id:
            return rooms.pop(i)
    raise HTTPException(status_code=404, detail="Room not found")


@app.post("/room-bookings")
def book_room(booking: Booking):
    room = next((r for r in rooms if r["id"] == booking.room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Room not available")
    if booking.student_count <= 0:
        raise HTTPException(
            status_code=400, detail="Student count must be > 0")
    if booking.student_count > room["capacity"]:
        raise HTTPException(status_code=400, detail="Exceeds capacity")
    if booking.slot not in ["MORNING", "AFTERNOON", "EVENING"]:
        raise HTTPException(status_code=400, detail="Invalid slot")

    for b in room_bookings:
        if b["room_id"] == booking.room_id and b["date"] == booking.date and b["slot"] == booking.slot:
            raise HTTPException(
                status_code=400, detail="Room already booked for this slot")

    new_booking = booking.model_dump()
    new_booking["id"] = len(room_bookings) + 1
    room_bookings.append(new_booking)
    return new_booking


@app.get("/room-bookings")
def get_bookings():
    return room_bookings

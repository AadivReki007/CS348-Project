from datetime import datetime

from app import app
from models import (
    db,
    User,
    Building,
    Room,
    Reservation,
    Amenity,
    RoomAmenity,
)


with app.app_context():
    db.create_all()

    if User.query.first() is not None:
        print("Database already contains data. Skipping seed.")
        raise SystemExit(0)

    # Clear existing data
    RoomAmenity.query.delete()
    Reservation.query.delete()
    Amenity.query.delete()
    Room.query.delete()
    Building.query.delete()
    User.query.delete()

    db.session.commit()

    # -------------------------
    # Users
    # -------------------------

    users = [
        User(
            name="Alex Johnson",
            email="alex@example.com"
        ),
        User(
            name="Sarah Smith",
            email="sarah@example.com"
        ),
        User(
            name="John Lee",
            email="john@example.com"
        ),
        User(
            name="Emily Davis",
            email="emily@example.com"
        ),
    ]

    db.session.add_all(users)

    # -------------------------
    # Buildings
    # -------------------------

    walc = Building(
        name="WALC",
        address="340 Centennial Mall"
    )

    hicks = Building(
        name="HICKS",
        address="504 Mitch Daniels Blvd"
    )

    hsse = Building(
        name="HSSE",
        address="504 Mitch Daniels Blvd"
    )

    db.session.add_all([
        walc,
        hicks,
        hsse
    ])

    db.session.flush()

    # -------------------------
    # Rooms
    # -------------------------

    rooms = [
        Room(
            building_id=walc.building_id,
            room_number="201",
            capacity=6
        ),
        Room(
            building_id=walc.building_id,
            room_number="205",
            capacity=8
        ),
        Room(
            building_id=walc.building_id,
            room_number="301",
            capacity=4
        ),
        Room(
            building_id=hicks.building_id,
            room_number="B12",
            capacity=6
        ),
        Room(
            building_id=hicks.building_id,
            room_number="B14",
            capacity=10
        ),
        Room(
            building_id=hsse.building_id,
            room_number="144",
            capacity=8
        ),
    ]

    db.session.add_all(rooms)

    # -------------------------
    # Amenities
    # -------------------------

    amenities = [
        Amenity(name="Whiteboard"),
        Amenity(name="Projector"),
        Amenity(name="TV"),
        Amenity(name="Large Monitor"),
    ]

    db.session.add_all(amenities)

    db.session.flush()

    # -------------------------
    # Room amenities
    # -------------------------

    room_amenities = [
        RoomAmenity(
            room_id=rooms[0].room_id,
            amenity_id=amenities[0].amenity_id
        ),
        RoomAmenity(
            room_id=rooms[0].room_id,
            amenity_id=amenities[2].amenity_id
        ),
        RoomAmenity(
            room_id=rooms[1].room_id,
            amenity_id=amenities[0].amenity_id
        ),
        RoomAmenity(
            room_id=rooms[1].room_id,
            amenity_id=amenities[1].amenity_id
        ),
    ]

    db.session.add_all(room_amenities)

    # -------------------------
    # Reservations
    # -------------------------

    reservations = [
        Reservation(
            user_id=users[0].user_id,
            room_id=rooms[0].room_id,
            start_time=datetime(2026, 11, 3, 13, 0),
            end_time=datetime(2026, 11, 3, 14, 0),
            status="Completed"
        ),
        Reservation(
            user_id=users[1].user_id,
            room_id=rooms[1].room_id,
            start_time=datetime(2026, 11, 5, 15, 0),
            end_time=datetime(2026, 11, 5, 17, 0),
            status="Completed"
        ),
        Reservation(
            user_id=users[2].user_id,
            room_id=rooms[3].room_id,
            start_time=datetime(2026, 11, 10, 9, 0),
            end_time=datetime(2026, 11, 10, 10, 30),
            status="Completed"
        ),
        Reservation(
            user_id=users[0].user_id,
            room_id=rooms[2].room_id,
            start_time=datetime(2026, 11, 15, 14, 0),
            end_time=datetime(2026, 11, 15, 15, 30),
            status="Confirmed"
        ),
        Reservation(
            user_id=users[3].user_id,
            room_id=rooms[5].room_id,
            start_time=datetime(2026, 11, 18, 12, 0),
            end_time=datetime(2026, 11, 18, 13, 0),
            status="Confirmed"
        ),
    ]

    db.session.add_all(reservations)

    db.session.commit()

    print("Database seeded successfully!")
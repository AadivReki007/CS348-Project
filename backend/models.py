from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)

    reservations = db.relationship(
        "Reservation",
        back_populates="user"
    )


class Building(db.Model):
    __tablename__ = "buildings"

    building_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)

    rooms = db.relationship(
        "Room",
        back_populates="building"
    )


class Room(db.Model):
    __tablename__ = "rooms"

    room_id = db.Column(db.Integer, primary_key=True)

    building_id = db.Column(
        db.Integer,
        db.ForeignKey("buildings.building_id"),
        nullable=False,
        index=True
    )

    room_number = db.Column(db.String(20), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)

    building = db.relationship(
        "Building",
        back_populates="rooms"
    )

    reservations = db.relationship(
        "Reservation",
        back_populates="room"
    )


class Reservation(db.Model):
    __tablename__ = "reservations"

    reservation_id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=False
    )

    room_id = db.Column(
        db.Integer,
        db.ForeignKey("rooms.room_id"),
        nullable=False,
        index=True
    )

    start_time = db.Column(
        db.DateTime,
        nullable=False,
        index=True
    )

    end_time = db.Column(
        db.DateTime,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="Confirmed"
    )

    user = db.relationship(
        "User",
        back_populates="reservations"
    )

    room = db.relationship(
        "Room",
        back_populates="reservations"
    )


class Amenity(db.Model):
    __tablename__ = "amenities"

    amenity_id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        nullable=False,
        unique=True
    )


class RoomAmenity(db.Model):
    __tablename__ = "room_amenities"

    room_id = db.Column(
        db.Integer,
        db.ForeignKey("rooms.room_id"),
        primary_key=True
    )

    amenity_id = db.Column(
        db.Integer,
        db.ForeignKey("amenities.amenity_id"),
        primary_key=True
    )
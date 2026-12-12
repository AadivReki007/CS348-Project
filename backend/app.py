from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS

from models import db, User, Building, Room, Reservation
from sqlalchemy.exc import SQLAlchemyError

from sqlalchemy import event
from sqlalchemy.engine import Engine

@event.listens_for(Engine, "connect")
def configure_sqlite(dbapi_connection, connection_record):
    previous_autocommit = dbapi_connection.autocommit

    dbapi_connection.autocommit = True

    try:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()
    finally:
        dbapi_connection.autocommit = previous_autocommit

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cs348.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "isolation_level": "SERIALIZABLE",
    "connect_args": {
        "autocommit": False,
        "timeout": 10
    }
}

db.init_app(app)
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": ["http://localhost:5173"]
        }
    }
)


@app.route("/")
def home():
    return "CS348 Study Room Reservation API"


# USERS

@app.route("/api/users", methods=["GET"])
def get_users():
    users = User.query.order_by(User.name).all()

    return jsonify([
        {
            "user_id": user.user_id,
            "name": user.name,
            "email": user.email
        }
        for user in users
    ])


# BUILDINGS

@app.route("/api/buildings", methods=["GET"])
def get_buildings():
    buildings = Building.query.order_by(Building.name).all()

    return jsonify([
        {
            "building_id": building.building_id,
            "name": building.name,
            "address": building.address
        }
        for building in buildings
    ])


# ROOMS

@app.route("/api/rooms", methods=["GET"])
def get_rooms():
    building_id = request.args.get("building_id", type=int)

    query = Room.query

    if building_id is not None:
        query = query.filter(Room.building_id == building_id)

    rooms = query.order_by(Room.room_number).all()

    return jsonify([
        {
            "room_id": room.room_id,
            "building_id": room.building_id,
            "building_name": room.building.name,
            "room_number": room.room_number,
            "capacity": room.capacity
        }
        for room in rooms
    ])


# RESERVATIONS - READ

@app.route("/api/reservations", methods=["GET"])
def get_reservations():
    reservations = (
        Reservation.query
        .order_by(Reservation.start_time)
        .all()
    )

    return jsonify([
        reservation_to_dict(reservation)
        for reservation in reservations
    ])


# RESERVATIONS - CREATE

@app.route("/api/reservations", methods=["POST"])
def create_reservation():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    required_fields = [
        "user_id",
        "room_id",
        "start_time",
        "end_time",
        "status"
    ]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "error": f"Missing required field: {field}"
            }), 400

    try:
        start_time = datetime.fromisoformat(data["start_time"])
        end_time = datetime.fromisoformat(data["end_time"])
    except ValueError:
        return jsonify({
            "error": "Invalid date/time format"
        }), 400

    if end_time <= start_time:
        return jsonify({
            "error": "End time must be after start time"
        }), 400

    allowed_statuses = {
        "Confirmed",
        "Cancelled",
        "Completed"
    }

    if data["status"] not in allowed_statuses:
        return jsonify({
            "error": "Invalid reservation status"
        }), 400

    user = db.session.get(User, data["user_id"])
    room = db.session.get(Room, data["room_id"])

    if user is None:
        return jsonify({
            "error": "User not found"
        }), 404

    if room is None:
        return jsonify({
            "error": "Room not found"
        }), 404

    reservation = Reservation(
        user_id=data["user_id"],
        room_id=data["room_id"],
        start_time=start_time,
        end_time=end_time,
        status=data["status"]
    )

    db.session.add(reservation)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "error": "Database transaction failed"
        }), 500

    return jsonify(
        reservation_to_dict(reservation)
    ), 201

# RESERVATIONS - UPDATE

@app.route("/api/reservations/<int:reservation_id>", methods=["PUT"])
def update_reservation(reservation_id):
    reservation = db.session.get(
        Reservation,
        reservation_id
    )

    if reservation is None:
        return jsonify({
            "error": "Reservation not found"
        }), 404

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body is required"
        }), 400

    try:
        user_id = int(data["user_id"])
        room_id = int(data["room_id"])
        start_time = datetime.fromisoformat(data["start_time"])
        end_time = datetime.fromisoformat(data["end_time"])
        status = data["status"]

    except (KeyError, ValueError, TypeError):
        return jsonify({
            "error": "Invalid reservation data"
        }), 400

    if end_time <= start_time:
        return jsonify({
            "error": "End time must be after start time"
        }), 400

    allowed_statuses = {
        "Confirmed",
        "Cancelled",
        "Completed"
    }

    if status not in allowed_statuses:
        return jsonify({
            "error": "Invalid reservation status"
        }), 400

    user = db.session.get(User, user_id)
    room = db.session.get(Room, room_id)

    if user is None:
        return jsonify({
            "error": "User not found"
        }), 404

    if room is None:
        return jsonify({
            "error": "Room not found"
        }), 404

    reservation.user_id = user_id
    reservation.room_id = room_id
    reservation.start_time = start_time
    reservation.end_time = end_time
    reservation.status = status

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "error": "Database transaction failed"
        }), 500

    return jsonify(
        reservation_to_dict(reservation)
    )


# RESERVATIONS - DELETE

@app.route("/api/reservations/<int:reservation_id>", methods=["DELETE"])
def delete_reservation(reservation_id):
    reservation = db.session.get(
        Reservation,
        reservation_id
    )

    if reservation is None:
        return jsonify({
            "error": "Reservation not found"
        }), 404

    db.session.delete(reservation)
    
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "error": "Database transaction failed"
        }), 500

    return jsonify({
        "message": "Reservation deleted successfully"
    })


# HELPER FUNCTION

def reservation_to_dict(reservation):
    return {
        "reservation_id": reservation.reservation_id,
        "user_id": reservation.user_id,
        "user_name": reservation.user.name,

        "room_id": reservation.room_id,
        "room_number": reservation.room.room_number,

        "building_id": reservation.room.building.building_id,
        "building_name": reservation.room.building.name,

        "start_time": reservation.start_time.isoformat(),
        "end_time": reservation.end_time.isoformat(),

        "status": reservation.status
    }


@app.route("/api/report", methods=["GET"])
def get_report():
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    building_id = request.args.get(
        "building_id",
        type=int
    )

    room_id = request.args.get(
        "room_id",
        type=int
    )

    status = request.args.get("status")

    query = Reservation.query

    # Filter by start date
    if start_date:
        try:
            start_datetime = datetime.fromisoformat(
                start_date
            )

            query = query.filter(
                Reservation.start_time >= start_datetime
            )

        except ValueError:
            return jsonify({
                "error": "Invalid start_date"
            }), 400

    # Filter by end date
    if end_date:
        try:
            end_datetime = datetime.fromisoformat(
                end_date
            )

            query = query.filter(
                Reservation.start_time <= end_datetime
            )

        except ValueError:
            return jsonify({
                "error": "Invalid end_date"
            }), 400

    # Filter by building
    if building_id is not None:
        query = query.join(Room).filter(
            Room.building_id == building_id
        )

    # Filter by room
    if room_id is not None:
        query = query.filter(
            Reservation.room_id == room_id
        )

    # Filter by status
    if status:
        query = query.filter(
            Reservation.status == status
        )

    reservations = (
        query
        .order_by(Reservation.start_time)
        .all()
    )

    total_reservations = len(reservations)

    total_minutes = 0

    for reservation in reservations:
        duration = (
            reservation.end_time
            - reservation.start_time
        )

        total_minutes += duration.total_seconds() / 60

    if total_reservations > 0:
        average_duration = (
            total_minutes / total_reservations
        )
    else:
        average_duration = 0

    total_hours = total_minutes / 60

    return jsonify({
        "reservations": [
            reservation_to_dict(reservation)
            for reservation in reservations
        ],

        "statistics": {
            "total_reservations": total_reservations,
            "total_hours": round(total_hours, 2),
            "average_duration_minutes": round(
                average_duration,
                2
            )
        }
    })

if __name__ == "__main__":
    app.run(debug=False)
# CS348 — Study Room Reservation System

A database-backed web application developed for CS348

## Technology Stack

- Frontend: React, Vite
- Backend: Python 3.12, Flask
- Database: SQLite
- ORM: SQLAlchemy

## Features

- Create, edit, and delete study room reservations.
- Dynamically populate student, building, and room dropdowns from the database.
- Filter reservation reports by date, building, room, and status.
- Display reservation counts, total reserved hours, and average reservation duration.

## Database Design

The database consists of six relational tables:

- Users
- Buildings
- Rooms
- Reservations
- Amenities
- RoomAmenities

## Database Concepts

- Primary and foreign keys
- One-to-many and many-to-many relationships
- Parameterized database queries
- Database indexing
- Transactions, commits, and rollbacks
- Serializable transaction isolation

## Local Setup

### Backend

Navigate to the backend directory, create and activate a Python virtual environment, and run:

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

### Frontend

Navigate to the frontend directory and run:

```bash
npm ci
npm run dev
```

Open `http://localhost:5173` to access the application.

## Deployment

The application is deployed on Google Cloud Platform
using a Compute Engine virtual machine.

- Operating system: Ubuntu 24.04 LTS
- Web server: Nginx
- Backend server: Gunicorn
- Frontend: React production build
- Database: SQLite on Google Cloud persistent disk

Application URL: http://35.209.0.21
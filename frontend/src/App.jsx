import { useEffect, useState } from "react";
import "./App.css";

const API = "/api";

function App() {
  const [page, setPage] = useState("reservations");

  const [users, setUsers] = useState([]);
  const [buildings, setBuildings] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [reservations, setReservations] = useState([]);

  const [editingId, setEditingId] = useState(null);

  const [form, setForm] = useState({
    user_id: "",
    building_id: "",
    room_id: "",
    start_time: "",
    end_time: "",
    status: "Confirmed",
  });

  const [reportFilters, setReportFilters] = useState({
    start_date: "",
    end_date: "",
    building_id: "",
    room_id: "",
    status: "",
  });

  const [reportRooms, setReportRooms] = useState([]);
  const [reportData, setReportData] = useState(null);

  useEffect(() => {
    loadUsers();
    loadBuildings();
    loadReservations();
  }, []);

  async function loadUsers() {
    const response = await fetch(`${API}/users`);
    const data = await response.json();
    setUsers(data);
  }

  async function loadBuildings() {
    const response = await fetch(`${API}/buildings`);
    const data = await response.json();
    setBuildings(data);
  }

  async function loadReservations() {
    const response = await fetch(`${API}/reservations`);
    const data = await response.json();
    setReservations(data);
  }

  async function loadRooms(buildingId) {
    if (!buildingId) {
      setRooms([]);
      return;
    }

    const response = await fetch(
      `${API}/rooms?building_id=${buildingId}`
    );

    const data = await response.json();
    setRooms(data);
  }

  async function loadReportRooms(buildingId) {
    if (!buildingId) {
      setReportRooms([]);
      return;
    }

    const response = await fetch(
      `${API}/rooms?building_id=${buildingId}`
    );

    const data = await response.json();
    setReportRooms(data);
  }

  function handleFormChange(event) {
    const { name, value } = event.target;

    setForm((oldForm) => ({
      ...oldForm,
      [name]: value,
    }));

    if (name === "building_id") {
      setForm((oldForm) => ({
        ...oldForm,
        building_id: value,
        room_id: "",
      }));

      loadRooms(value);
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();

    const payload = {
      user_id: Number(form.user_id),
      room_id: Number(form.room_id),
      start_time: form.start_time,
      end_time: form.end_time,
      status: form.status,
    };

    let response;

    if (editingId === null) {
      response = await fetch(`${API}/reservations`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });
    } else {
      response = await fetch(
        `${API}/reservations/${editingId}`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(payload),
        }
      );
    }

    const result = await response.json();

    if (!response.ok) {
      alert(result.error || "Something went wrong.");
      return;
    }

    resetForm();
    await loadReservations();
  }

  function resetForm() {
    setEditingId(null);

    setForm({
      user_id: "",
      building_id: "",
      room_id: "",
      start_time: "",
      end_time: "",
      status: "Confirmed",
    });

    setRooms([]);
  }

  async function editReservation(reservation) {
    const buildingId = String(reservation.building_id);

    await loadRooms(buildingId);

    setEditingId(reservation.reservation_id);

    setForm({
      user_id: String(reservation.user_id),
      building_id: buildingId,
      room_id: String(reservation.room_id),
      start_time: reservation.start_time.slice(0, 16),
      end_time: reservation.end_time.slice(0, 16),
      status: reservation.status,
    });

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }

  async function deleteReservation(id) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this reservation?"
    );

    if (!confirmed) {
      return;
    }

    const response = await fetch(
      `${API}/reservations/${id}`,
      {
        method: "DELETE",
      }
    );

    if (!response.ok) {
      const result = await response.json();
      alert(result.error || "Could not delete reservation.");
      return;
    }

    await loadReservations();
  }

  function handleReportChange(event) {
    const { name, value } = event.target;

    setReportFilters((oldFilters) => ({
      ...oldFilters,
      [name]: value,
    }));

    if (name === "building_id") {
      setReportFilters((oldFilters) => ({
        ...oldFilters,
        building_id: value,
        room_id: "",
      }));

      loadReportRooms(value);
    }
  }

  async function generateReport(event) {
    event.preventDefault();

    const params = new URLSearchParams();

    if (reportFilters.start_date) {
      params.append(
        "start_date",
        `${reportFilters.start_date}T00:00:00`
      );
    }

    if (reportFilters.end_date) {
      params.append(
        "end_date",
        `${reportFilters.end_date}T23:59:59`
      );
    }

    if (reportFilters.building_id) {
      params.append(
        "building_id",
        reportFilters.building_id
      );
    }

    if (reportFilters.room_id) {
      params.append(
        "room_id",
        reportFilters.room_id
      );
    }

    if (reportFilters.status) {
      params.append(
        "status",
        reportFilters.status
      );
    }

    const response = await fetch(
      `${API}/report?${params.toString()}`
    );

    const data = await response.json();

    if (!response.ok) {
      alert(data.error || "Could not generate report.");
      return;
    }

    setReportData(data);
  }

  function formatDateTime(value) {
    return new Date(value).toLocaleString();
  }

  return (
    <div className="app">
      <header>
        <h1>Study Room Reservation System</h1>

        <nav>
          <button
            onClick={() => setPage("reservations")}
            className={
              page === "reservations" ? "active" : ""
            }
          >
            Manage Reservations
          </button>

          <button
            onClick={() => setPage("report")}
            className={
              page === "report" ? "active" : ""
            }
          >
            Reservation Report
          </button>
        </nav>
      </header>

      {page === "reservations" ? (
        <>
          <section className="card">
            <h2>
              {editingId === null
                ? "Create Reservation"
                : "Edit Reservation"}
            </h2>

            <form onSubmit={handleSubmit}>
              <label>
                Student
                <select
                  name="user_id"
                  value={form.user_id}
                  onChange={handleFormChange}
                  required
                >
                  <option value="">
                    Select a student
                  </option>

                  {users.map((user) => (
                    <option
                      key={user.user_id}
                      value={user.user_id}
                    >
                      {user.name}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Building
                <select
                  name="building_id"
                  value={form.building_id}
                  onChange={handleFormChange}
                  required
                >
                  <option value="">
                    Select a building
                  </option>

                  {buildings.map((building) => (
                    <option
                      key={building.building_id}
                      value={building.building_id}
                    >
                      {building.name}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Room
                <select
                  name="room_id"
                  value={form.room_id}
                  onChange={handleFormChange}
                  required
                  disabled={!form.building_id}
                >
                  <option value="">
                    Select a room
                  </option>

                  {rooms.map((room) => (
                    <option
                      key={room.room_id}
                      value={room.room_id}
                    >
                      {room.room_number} - Capacity{" "}
                      {room.capacity}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Start Time
                <input
                  type="datetime-local"
                  name="start_time"
                  value={form.start_time}
                  onChange={handleFormChange}
                  required
                />
              </label>

              <label>
                End Time
                <input
                  type="datetime-local"
                  name="end_time"
                  value={form.end_time}
                  onChange={handleFormChange}
                  required
                />
              </label>

              <label>
                Status
                <select
                  name="status"
                  value={form.status}
                  onChange={handleFormChange}
                >
                  <option value="Confirmed">
                    Confirmed
                  </option>
                  <option value="Completed">
                    Completed
                  </option>
                  <option value="Cancelled">
                    Cancelled
                  </option>
                </select>
              </label>

              <div className="form-buttons">
                <button type="submit">
                  {editingId === null
                    ? "Create Reservation"
                    : "Save Changes"}
                </button>

                {editingId !== null && (
                  <button
                    type="button"
                    onClick={resetForm}
                    className="secondary"
                  >
                    Cancel Edit
                  </button>
                )}
              </div>
            </form>
          </section>

          <section className="card">
            <h2>Existing Reservations</h2>

            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Student</th>
                    <th>Building</th>
                    <th>Room</th>
                    <th>Start</th>
                    <th>End</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {reservations.map((reservation) => (
                    <tr key={reservation.reservation_id}>
                      <td>{reservation.user_name}</td>
                      <td>
                        {reservation.building_name}
                      </td>
                      <td>{reservation.room_number}</td>
                      <td>
                        {formatDateTime(
                          reservation.start_time
                        )}
                      </td>
                      <td>
                        {formatDateTime(
                          reservation.end_time
                        )}
                      </td>
                      <td>{reservation.status}</td>
                      <td>
                        <button
                          onClick={() =>
                            editReservation(reservation)
                          }
                        >
                          Edit
                        </button>

                        <button
                          className="danger"
                          onClick={() =>
                            deleteReservation(
                              reservation.reservation_id
                            )
                          }
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      ) : (
        <>
          <section className="card">
            <h2>Reservation Report</h2>

            <form onSubmit={generateReport}>
              <label>
                From Date
                <input
                  type="date"
                  name="start_date"
                  value={reportFilters.start_date}
                  onChange={handleReportChange}
                />
              </label>

              <label>
                To Date
                <input
                  type="date"
                  name="end_date"
                  value={reportFilters.end_date}
                  onChange={handleReportChange}
                />
              </label>

              <label>
                Building
                <select
                  name="building_id"
                  value={reportFilters.building_id}
                  onChange={handleReportChange}
                >
                  <option value="">
                    All Buildings
                  </option>

                  {buildings.map((building) => (
                    <option
                      key={building.building_id}
                      value={building.building_id}
                    >
                      {building.name}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Room
                <select
                  name="room_id"
                  value={reportFilters.room_id}
                  onChange={handleReportChange}
                  disabled={
                    !reportFilters.building_id
                  }
                >
                  <option value="">
                    All Rooms
                  </option>

                  {reportRooms.map((room) => (
                    <option
                      key={room.room_id}
                      value={room.room_id}
                    >
                      {room.room_number}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Status
                <select
                  name="status"
                  value={reportFilters.status}
                  onChange={handleReportChange}
                >
                  <option value="">All Statuses</option>
                  <option value="Confirmed">
                    Confirmed
                  </option>
                  <option value="Completed">
                    Completed
                  </option>
                  <option value="Cancelled">
                    Cancelled
                  </option>
                </select>
              </label>

              <button type="submit">
                Generate Report
              </button>
            </form>
          </section>

          {reportData && (
            <>
              <section className="statistics">
                <div className="stat-card">
                  <h3>Total Reservations</h3>
                  <p>
                    {
                      reportData.statistics
                        .total_reservations
                    }
                  </p>
                </div>

                <div className="stat-card">
                  <h3>Total Reserved Hours</h3>
                  <p>
                    {reportData.statistics.total_hours}
                  </p>
                </div>

                <div className="stat-card">
                  <h3>Average Duration</h3>
                  <p>
                    {
                      reportData.statistics
                        .average_duration_minutes
                    }{" "}
                    min
                  </p>
                </div>
              </section>

              <section className="card">
                <h2>Report Results</h2>

                <div className="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>Student</th>
                        <th>Building</th>
                        <th>Room</th>
                        <th>Start</th>
                        <th>End</th>
                        <th>Status</th>
                      </tr>
                    </thead>

                    <tbody>
                      {reportData.reservations.map(
                        (reservation) => (
                          <tr
                            key={
                              reservation.reservation_id
                            }
                          >
                            <td>
                              {reservation.user_name}
                            </td>
                            <td>
                              {
                                reservation.building_name
                              }
                            </td>
                            <td>
                              {reservation.room_number}
                            </td>
                            <td>
                              {formatDateTime(
                                reservation.start_time
                              )}
                            </td>
                            <td>
                              {formatDateTime(
                                reservation.end_time
                              )}
                            </td>
                            <td>
                              {reservation.status}
                            </td>
                          </tr>
                        )
                      )}
                    </tbody>
                  </table>
                </div>
              </section>
            </>
          )}
        </>
      )}
    </div>
  );
}

export default App;
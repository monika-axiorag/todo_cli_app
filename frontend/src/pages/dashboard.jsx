// src/pages/Dashboard.jsx

import { useEffect, useState } from "react";
import API from "../api";

export default function Dashboard() {
  const user = JSON.parse(localStorage.getItem("user") || "{}");

  const isAdmin = user.role === "admin";

  const [tasks, setTasks] = useState([]);
  const [popup, setPopup] = useState("");

  const [stats, setStats] = useState({
    total_tasks: 0,
    completed_tasks: 0,
    pending_tasks: 0,
  });

  const [task, setTask] = useState({
    title: "",
    description: "",
  });

  const [bulkTasks, setBulkTasks] = useState([
    { title: "", description: "" },
  ]);

  // ---------------- LOGOUT ----------------
  const logout = () => {
    localStorage.clear();
    window.location.href = "/";
  };

  // ---------------- ERROR HANDLER ----------------
  const handleApiError = (err) => {
    const status = err?.response?.status;

    if (status === 429) {
      setPopup(
        "Too many requests detected. Session expired. Please login again."
      );

      setTimeout(() => {
        logout();
      }, 2500);
    } else if (status === 401) {
      logout();
    } else {
      setPopup("Something went wrong.");
    }
  };

  // ---------------- LOAD DATA ----------------
  const loadData = async () => {
    try {
      const taskRes = await API.get("/tasks/db");
      setTasks(taskRes.data);

      const statsRes = await API.get(`/auth/${user.id}/stats`);
      setStats(statsRes.data);
    } catch (err) {
      handleApiError(err);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // ---------------- SINGLE TASK ----------------
  const addTask = async () => {
    try {
      await API.post("/tasks/db", task);

      setTask({
        title: "",
        description: "",
      });

      loadData();
    } catch (err) {
      handleApiError(err);
    }
  };

  // ---------------- BULK TASK ----------------
  const addRow = () => {
    setBulkTasks([
      ...bulkTasks,
      { title: "", description: "" },
    ]);
  };

  const removeRow = (index) => {
    const updated = [...bulkTasks];
    updated.splice(index, 1);
    setBulkTasks(updated);
  };

  const updateRow = (index, field, value) => {
    const updated = [...bulkTasks];
    updated[index][field] = value;
    setBulkTasks(updated);
  };

  const submitBulkTasks = async () => {
    try {
      const filtered = bulkTasks.filter(
        (t) =>
          t.title.trim() &&
          t.description.trim()
      );

      if (!filtered.length) {
        setPopup("Please add at least one valid task.");
        return;
      }

      await API.post("/tasks/db/bulk", {
        tasks: filtered,
      });

      setBulkTasks([
        { title: "", description: "" },
      ]);

      loadData();
    } catch (err) {
      handleApiError(err);
    }
  };

  // ---------------- COMPLETE TASK ----------------
  const completeTask = async (id) => {
    try {
      await API.patch(`/tasks/db/${id}`);
      loadData();
    } catch (err) {
      handleApiError(err);
    }
  };

  return (
    <div className="dashboard">
      {/* POPUP */}
      {popup && (
        <div className="popup-overlay">
          <div className="popup-box">
            <h3>Alert</h3>
            <p>{popup}</p>

            <button
              onClick={() => setPopup("")}
            >
              OK
            </button>
          </div>
        </div>
      )}

      {/* SIDEBAR */}
      <aside className="sidebar">
        <h2>TaskFlow</h2>

        <div className="menu active">
          Dashboard
        </div>

        <div
          className="menu"
          onClick={logout}
        >
          Logout
        </div>
      </aside>

      {/* CONTENT */}
      <main className="content">
        <div className="topbar">
          <h1>
            Welcome, {user.username}
          </h1>
        </div>

        {/* STATS */}
        <div className="stats-grid">
          <div className="stat-card">
            <h3>Total</h3>
            <p>{stats.total_tasks}</p>
          </div>

          <div className="stat-card">
            <h3>Completed</h3>
            <p>{stats.completed_tasks}</p>
          </div>

          <div className="stat-card">
            <h3>Pending</h3>
            <p>{stats.pending_tasks}</p>
          </div>
        </div>

        {/* NORMAL USER */}
        {!isAdmin && (
          <div className="task-form">
            <h2>Create Task</h2>

            <input
              placeholder="Title"
              value={task.title}
              onChange={(e) =>
                setTask({
                  ...task,
                  title: e.target.value,
                })
              }
            />

            <textarea
              placeholder="Description"
              value={task.description}
              onChange={(e) =>
                setTask({
                  ...task,
                  description:
                    e.target.value,
                })
              }
            />

            <button onClick={addTask}>
              Add Task
            </button>
          </div>
        )}

        {/* ADMIN */}
        {isAdmin && (
          <div className="task-form">
            <div
              style={{
                display: "flex",
                justifyContent:
                  "space-between",
                alignItems: "center",
              }}
            >
              <h2>
                Create Multiple Tasks
              </h2>

              <button
                onClick={addRow}
                style={{
                  width: "40px",
                  height: "40px",
                  fontSize: "24px",
                }}
              >
                +
              </button>
            </div>

            {bulkTasks.map(
              (item, index) => (
                <div
                  key={index}
                  style={{
                    marginBottom:
                      "20px",
                    borderBottom:
                      "1px solid #ddd",
                    paddingBottom:
                      "15px",
                  }}
                >
                  <input
                    placeholder="Title"
                    value={item.title}
                    onChange={(e) =>
                      updateRow(
                        index,
                        "title",
                        e.target
                          .value
                      )
                    }
                  />

                  <textarea
                    placeholder="Description"
                    value={
                      item.description
                    }
                    onChange={(e) =>
                      updateRow(
                        index,
                        "description",
                        e.target
                          .value
                      )
                    }
                  />

                  {bulkTasks.length >
                    1 && (
                    <button
                      onClick={() =>
                        removeRow(
                          index
                        )
                      }
                      style={{
                        background:
                          "red",
                        marginTop:
                          "8px",
                      }}
                    >
                      Remove
                    </button>
                  )}
                </div>
              )
            )}

            <button
              onClick={
                submitBulkTasks
              }
            >
              Add All Tasks
            </button>
          </div>
        )}

        {/* TASK LIST */}
        <div className="task-list">
          <h2>Your Tasks</h2>

          {tasks.map((item) => (
            <div
              className="task-card"
              key={item.id}
            >
              <div>
                <h3>{item.title}</h3>
                <p>
                  {item.description}
                </p>
              </div>

              <button
                onClick={() =>
                  completeTask(
                    item.id
                  )
                }
              >
                {item.completed
                  ? "Done"
                  : "Complete"}
              </button>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
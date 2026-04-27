// src/pages/Dashboard.jsx

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../api";

export default function Dashboard() {
  const navigate = useNavigate();

  const user = JSON.parse(
  localStorage.getItem("user") || "{}"
);

  const [tasks, setTasks] = useState([]);
  const [stats, setStats] = useState({
    total_tasks: 0,
    completed_tasks: 0,
    pending_tasks: 0,
  });

  const [task, setTask] = useState({
    title: "",
    description: "",
  });

  const loadData = async () => {
    try {
      const taskRes = await API.get("/tasks/db");
      setTasks(taskRes.data);

      const statsRes = await API.get(`/auth/${user.id}/stats`);
      setStats(statsRes.data);
    } catch (err) {
      logout();
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const addTask = async () => {
    try {
      await API.post("/tasks/db", task);
      setTask({ title: "", description: "" });
      loadData();
    } catch (err) {
      alert("Failed to create task");
    }
  };

  const completeTask = async (id) => {
    try {
      await API.patch(`/tasks/db/${id}`);
      loadData();
    } catch (err) {
      alert("Failed to update task");
    }
  };

  const logout = () => {
    localStorage.clear();
    navigate("/");
  };

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <h2>TaskFlow</h2>

        <div className="menu active">Dashboard</div>

        <div className="menu" onClick={logout}>
          Logout
        </div>
      </aside>

      <main className="content">
        <div className="topbar">
          <h1>Welcome, {user.username}</h1>
        </div>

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

        <div className="task-form">
          <h2>Create Task</h2>

          <input
            placeholder="Title"
            value={task.title}
            onChange={(e) =>
              setTask({ ...task, title: e.target.value })
            }
          />

          <textarea
            placeholder="Description"
            value={task.description}
            onChange={(e) =>
              setTask({
                ...task,
                description: e.target.value,
              })
            }
          />

          <button onClick={addTask}>Add Task</button>
        </div>

        <div className="task-list">
          <h2>Your Tasks</h2>

          {tasks.map((item) => (
            <div className="task-card" key={item.id}>
              <div>
                <h3>{item.title}</h3>
                <p>{item.description}</p>
              </div>

              <button onClick={() => completeTask(item.id)}>
                {item.completed ? "Done" : "Complete"}
              </button>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
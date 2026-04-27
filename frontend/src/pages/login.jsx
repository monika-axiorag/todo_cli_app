// src/pages/Login.jsx

import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import API from "../api";

export default function Login() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    username: "",
    password: "",
  });

  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    try {
      setLoading(true);

      const res = await API.post("/auth/login", form);

      localStorage.setItem("token", res.data.access_token);
      localStorage.setItem(
        "refresh_token",
        res.data.refresh_token
      );
      localStorage.setItem(
        "user",
        JSON.stringify(res.data.user)
      );

      navigate("/dashboard");
    } catch (err) {
      alert("Invalid username or password");
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleLogin = () => {
    window.location.href =
      "http://127.0.0.1:8000/auth/google/login";
  };

  return (
    <div className="auth-page">
      <div className="left-panel">
        <h1>TaskFlow</h1>
        <p>Organize your life beautifully.</p>
      </div>

      <div className="auth-card">
        <h2>Welcome Back</h2>
        <p>Login to continue</p>

        <input
          placeholder="Username"
          value={form.username}
          onChange={(e) =>
            setForm({
              ...form,
              username: e.target.value,
            })
          }
        />

        <input
          type="password"
          placeholder="Password"
          value={form.password}
          onChange={(e) =>
            setForm({
              ...form,
              password: e.target.value,
            })
          }
        />

        <button onClick={handleLogin}>
          {loading ? "Logging in..." : "Login"}
        </button>

        {/* Google Logo Button */}
        <div
          style={{
            display: "flex",
            justifyContent: "center",
            marginTop: "18px",
          }}
        >
          <button
            onClick={handleGoogleLogin}
            style={{
              width: "52px",
              height: "52px",
              borderRadius: "50%",
              border: "1px solid #ddd",
              background: "#fff",
              cursor: "pointer",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              boxShadow:
                "0 4px 10px rgba(0,0,0,0.08)",
            }}
          >
            <img
              src="https://developers.google.com/identity/images/g-logo.png"
              alt="Google Login"
              style={{
                width: "24px",
                height: "24px",
              }}
            />
          </button>
        </div>

        <span
          style={{
            marginTop: "18px",
            display: "block",
            textAlign: "center",
          }}
        >
          No account?{" "}
          <Link to="/register">Register</Link>
        </span>
      </div>
    </div>
  );
}
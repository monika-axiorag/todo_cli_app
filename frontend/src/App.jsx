import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import { useEffect, useState } from "react";
import axios from "axios";

import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import OAuthSuccess from "./pages/OAuthSuccess";

function ProtectedRoute({
  children,
  loading,
}) {
  const token =
    localStorage.getItem("token");

  if (loading) {
    return <div>Loading...</div>;
  }

  return token ? (
    children
  ) : (
    <Navigate to="/" />
  );
}

export default function App() {
  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    const initAuth = async () => {
      const token =
        localStorage.getItem("token");

      const refreshToken =
        localStorage.getItem(
          "refresh_token"
        );

      if (!token && !refreshToken) {
        setLoading(false);
        return;
      }

      if (!refreshToken) {
        setLoading(false);
        return;
      }

      try {
        const res = await axios.post(
          `http://localhost:8000/auth/refresh?refresh_token=${refreshToken}`
        );

        localStorage.setItem(
          "token",
          res.data.access_token
        );
      } catch (err) {
        localStorage.clear();
      } finally {
        setLoading(false);
      }
    };

    initAuth();
  }, []);

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={
            localStorage.getItem(
              "token"
            ) ? (
              <Navigate to="/dashboard" />
            ) : (
              <Login />
            )
          }
        />

        <Route
          path="/register"
          element={<Register />}
        />

        <Route
          path="/oauth-success"
          element={<OAuthSuccess />}
        />

        <Route
          path="/dashboard"
          element={
            <ProtectedRoute
              loading={loading}
            >
              <Dashboard />
            </ProtectedRoute>
          }
        />
      </Routes>
    </BrowserRouter>
  );
}
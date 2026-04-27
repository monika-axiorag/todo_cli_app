import { useEffect } from "react";
import { useNavigate } from "react-router-dom";

export default function OAuthSuccess() {
  const navigate = useNavigate();

  useEffect(() => {
    const params = new URLSearchParams(
      window.location.search
    );

    const accessToken =
      params.get("access_token");

    const refreshToken =
      params.get("refresh_token");

    const userId =
      params.get("user_id");

    const username =
      params.get("username");

    if (!accessToken) {
      navigate("/");
      return;
    }

    localStorage.setItem(
      "token",
      accessToken
    );

    if (refreshToken) {
      localStorage.setItem(
        "refresh_token",
        refreshToken
      );
    }

    localStorage.setItem(
      "user",
      JSON.stringify({
        id: Number(userId),
        username: username,
      })
    );

    navigate("/dashboard");
  }, [navigate]);

  return <div>Signing you in...</div>;
}
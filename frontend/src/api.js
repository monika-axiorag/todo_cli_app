import axios from "axios";

const API = axios.create({
  baseURL: "http://localhost:8000",
});

API.interceptors.request.use(
  (config) => {
    const token =
      localStorage.getItem("token");

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  }
);

API.interceptors.response.use(
  (response) => response,

  async (error) => {
    const originalRequest =
      error.config;

    if (
      error.response &&
      error.response.status === 401 &&
      !originalRequest._retry
    ) {
      originalRequest._retry = true;

      try {
        const refreshToken =
          localStorage.getItem(
            "refresh_token"
          );

        if (!refreshToken) {
          throw new Error(
            "No refresh token"
          );
        }

        const res = await axios.post(
          `http://localhost:8000/auth/refresh?refresh_token=${refreshToken}`
        );

        localStorage.setItem(
          "token",
          res.data.access_token
        );

        originalRequest.headers.Authorization =
          `Bearer ${res.data.access_token}`;

        return API(originalRequest);
      } catch (err) {
        localStorage.clear();
        window.location.href = "/";
      }
    }

    return Promise.reject(error);
  }
);

export default API;
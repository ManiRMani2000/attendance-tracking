import axios from "axios";

// Create Axios instance
const instance = axios.create({
  baseURL: "http://127.0.0.1:8000", // your FastAPI backend URL
  timeout: 10000,
});

// Request interceptor: add Authorization header automatically
instance.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor: handle token expiration / refresh
instance.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // Example: if 401 returned, token expired
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      const refreshToken = localStorage.getItem("refresh_token");
      if (refreshToken) {
        try {
          // Call refresh token endpoint
          const res = await axios.post(
            "/auth/refresh",
            { refresh_token: refreshToken },
            { baseURL: "http://127.0.0.1:8000" }
          );

          const newAccessToken = res.data.access_token;
          localStorage.setItem("access_token", newAccessToken);

          // Retry original request with new token
          originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
          return axios(originalRequest);
        } catch (refreshError) {
          console.error("Refresh token failed", refreshError);
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          window.location.href = "/login"; // redirect to login
        }
      } else {
        window.location.href = "/login"; // no refresh token, redirect to login
      }
    }

    return Promise.reject(error);
  }
);

export default instance;

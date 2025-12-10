import axios from "./axios";

// Login
export const login = async (email, password) => {
  const res = await axios.post("/auth/login", { username: email, password }); // OAuth2 expects "username"
  localStorage.setItem("access_token", res.data.access_token);
  localStorage.setItem("refresh_token", res.data.refresh_token);
  return res.data;
};

// Register
export const register = async (name, email, password) => {
  const res = await axios.post("/auth/register", { name, email, password });
  return res.data;
};

// Refresh token
export const refreshToken = async () => {
  const refresh_token = localStorage.getItem("refresh_token");
  if (!refresh_token) throw new Error("No refresh token found");

  const res = await axios.post("/auth/refresh", { token: refresh_token });
  localStorage.setItem("access_token", res.data.access_token);
  return res.data.access_token;
};

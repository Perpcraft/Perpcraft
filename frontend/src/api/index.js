import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 60000,
  headers: { "Content-Type": "application/json" },
});

export const checkHealth = () => api.get("/health", { baseURL: "/" });

export default api;

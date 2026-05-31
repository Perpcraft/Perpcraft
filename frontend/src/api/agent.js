import api from "./index.js";

export const getPersonas = () => api.get("/agent/personas");
export const simulate = (symbol) => api.post("/agent/simulate", { symbol });
export const generateSignal = (symbol, skipAgents = false) =>
  api.post("/signal/generate", { symbol, skip_agents: skipAgents });
export const generateAllSignals = (skipAgents = true) =>
  api.post("/signal/generate-all", { skip_agents: skipAgents });
export const getSignalHistory = (limit = 20, symbol = null) =>
  api.get("/signal/history", { params: { limit, ...(symbol && { symbol }) } });

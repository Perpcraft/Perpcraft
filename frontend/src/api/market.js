import api from "./index.js";

export const getMarkets = () => api.get("/market/");
export const getMarket = (symbol) => api.get(`/market/${symbol}`);
export const getSupportedMarkets = () => api.get("/market/supported");

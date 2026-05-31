import { createRouter, createWebHistory } from "vue-router";
import Dashboard from "@/views/Dashboard.vue";
import Signals from "@/views/Signals.vue";
import Terminal from "@/views/Terminal.vue";

const routes = [
  { path: "/", name: "Dashboard", component: Dashboard },
  { path: "/signals", name: "Signals", component: Signals },
  { path: "/terminal", name: "Terminal", component: Terminal },
];

export default createRouter({
  history: createWebHistory(),
  routes,
});

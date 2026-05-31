<template>
  <div id="perpcraft">
    <nav class="navbar">
      <div class="navbar-brand">
        <span class="logo">⚡</span>
        <span class="brand-name">Perpcraft</span>
        <span class="brand-tagline">Solana Perp AI Agent</span>
      </div>
      <div class="navbar-links">
        <router-link to="/">Dashboard</router-link>
        <router-link to="/signals">Signals</router-link>
        <router-link to="/terminal">Terminal</router-link>
      </div>
      <div class="navbar-status">
        <span class="status-dot" :class="connected ? 'online' : 'offline'"></span>
        <span>{{ connected ? "Live" : "Offline" }}</span>
      </div>
    </nav>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { checkHealth } from "@/api/index.js";

const connected = ref(false);

onMounted(async () => {
  try {
    await checkHealth();
    connected.value = true;
  } catch {
    connected.value = false;
  }
});
</script>

<style>
:root {
  --bg: #0a0a0f;
  --surface: #111118;
  --border: #1e1e2e;
  --accent: #9945ff;
  --accent2: #14f195;
  --text: #e2e8f0;
  --text-muted: #64748b;
  --long: #14f195;
  --short: #f43f5e;
  --neutral: #64748b;
  --font: "JetBrains Mono", "Fira Code", "Cascadia Code", monospace;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: var(--font);
  font-size: 13px;
  line-height: 1.6;
}

#perpcraft {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.navbar {
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 12px 24px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 100;
}

.navbar-brand {
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo { font-size: 18px; }

.brand-name {
  font-size: 16px;
  font-weight: 700;
  color: var(--accent);
}

.brand-tagline {
  font-size: 11px;
  color: var(--text-muted);
  border-left: 1px solid var(--border);
  padding-left: 10px;
}

.navbar-links {
  display: flex;
  gap: 16px;
  margin-left: auto;
}

.navbar-links a {
  color: var(--text-muted);
  text-decoration: none;
  font-size: 12px;
  transition: color 0.2s;
}

.navbar-links a:hover,
.navbar-links a.router-link-active {
  color: var(--accent2);
}

.navbar-status {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  color: var(--text-muted);
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
}

.status-dot.online { background: var(--accent2); }
.status-dot.offline { background: var(--short); }

.main-content {
  flex: 1;
  padding: 24px;
  max-width: 1400px;
  width: 100%;
  margin: 0 auto;
}
</style>

<template>
  <div class="signals-view">
    <div class="page-header">
      <h1>Signal History</h1>
      <div class="filters">
        <select v-model="filterSymbol" class="filter-select">
          <option value="">All Markets</option>
          <option v-for="s in supportedMarkets" :key="s" :value="s">{{ s }}</option>
        </select>
        <button class="btn-load" @click="load" :disabled="loading">
          {{ loading ? "Loading..." : "Load" }}
        </button>
      </div>
    </div>

    <div v-if="error" class="error-banner">{{ error }}</div>

    <div v-if="signals.length === 0 && !loading" class="empty-state">
      No signals yet. Generate one from the Dashboard.
    </div>

    <div class="signals-list">
      <SignalCard v-for="sig in signals" :key="sig.id" :signal="sig" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getSignalHistory } from "@/api/agent.js";
import SignalCard from "@/components/SignalCard.vue";

const signals = ref([]);
const loading = ref(false);
const error = ref(null);
const filterSymbol = ref("");
const supportedMarkets = ["SOL-PERP", "BTC-PERP", "ETH-PERP", "JTO-PERP", "WIF-PERP", "BONK-PERP", "JUP-PERP"];

async function load() {
  loading.value = true;
  error.value = null;
  try {
    const res = await getSignalHistory(50, filterSymbol.value || null);
    signals.value = res.data.signals;
  } catch (e) {
    error.value = e.response?.data?.error || "Failed to load signals";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<style scoped>
.signals-view { display: flex; flex-direction: column; gap: 20px; }

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.page-header h1 { font-size: 18px; color: var(--accent); }

.filters { display: flex; gap: 10px; }

.filter-select {
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text);
  padding: 6px 12px;
  border-radius: 6px;
  font-family: var(--font);
  font-size: 12px;
  cursor: pointer;
}

.btn-load {
  background: var(--accent);
  border: none;
  color: white;
  padding: 6px 14px;
  border-radius: 6px;
  cursor: pointer;
  font-family: var(--font);
  font-size: 12px;
}

.error-banner {
  background: rgba(244, 63, 94, 0.1);
  border: 1px solid var(--short);
  color: var(--short);
  padding: 10px 16px;
  border-radius: 6px;
  font-size: 12px;
}

.empty-state {
  text-align: center;
  color: var(--text-muted);
  padding: 60px 0;
  font-size: 13px;
}

.signals-list { display: flex; flex-direction: column; gap: 12px; }
</style>

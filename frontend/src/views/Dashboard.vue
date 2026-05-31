<template>
  <div class="dashboard">
    <div class="page-header">
      <h1>Market Overview</h1>
      <button class="btn-refresh" @click="loadMarkets" :disabled="loading">
        {{ loading ? "Loading..." : "Refresh" }}
      </button>
    </div>

    <div v-if="error" class="error-banner">{{ error }}</div>

    <div class="market-grid">
      <div
        v-for="market in markets"
        :key="market.symbol"
        class="market-card"
        @click="selectMarket(market.symbol)"
        :class="{ selected: selectedSymbol === market.symbol }"
      >
        <div class="card-header">
          <span class="symbol">{{ market.symbol }}</span>
          <span class="price">${{ formatPrice(market.price) }}</span>
        </div>
        <div class="card-stats">
          <div class="stat">
            <span class="stat-label">Funding 8h</span>
            <span class="stat-value" :class="market.funding_rate_8h > 0 ? 'positive' : 'negative'">
              {{ (market.funding_rate_8h * 100).toFixed(4) }}%
            </span>
          </div>
          <div class="stat">
            <span class="stat-label">OI Imbalance</span>
            <span class="stat-value" :class="market.oi_imbalance > 0 ? 'positive' : 'negative'">
              {{ (market.oi_imbalance * 100).toFixed(1) }}%
            </span>
          </div>
        </div>
      </div>
    </div>

    <div v-if="selectedSymbol" class="signal-panel">
      <div class="signal-panel-header">
        <h2>Generate Signal — {{ selectedSymbol }}</h2>
        <div class="signal-actions">
          <button class="btn-signal" @click="generateSignal(true)" :disabled="generating">
            Quick Signal
          </button>
          <button class="btn-signal btn-agents" @click="generateSignal(false)" :disabled="generating">
            Full Agent Debate
          </button>
        </div>
      </div>

      <div v-if="generating" class="generating-state">
        <span class="pulse">⚡</span> Running agent simulation...
      </div>

      <SignalCard v-if="currentSignal" :signal="currentSignal" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getMarkets } from "@/api/market.js";
import { generateSignal as apiGenerateSignal } from "@/api/agent.js";
import SignalCard from "@/components/SignalCard.vue";

const markets = ref([]);
const loading = ref(false);
const error = ref(null);
const selectedSymbol = ref(null);
const generating = ref(false);
const currentSignal = ref(null);

const formatPrice = (p) =>
  p >= 1000 ? p.toLocaleString("en", { maximumFractionDigits: 0 }) : p?.toFixed(4) ?? "—";

async function loadMarkets() {
  loading.value = true;
  error.value = null;
  try {
    const res = await getMarkets();
    markets.value = res.data.markets;
  } catch (e) {
    error.value = e.response?.data?.error || "Failed to load markets";
  } finally {
    loading.value = false;
  }
}

function selectMarket(symbol) {
  selectedSymbol.value = symbol;
  currentSignal.value = null;
}

async function generateSignal(skipAgents) {
  if (!selectedSymbol.value) return;
  generating.value = true;
  currentSignal.value = null;
  try {
    const res = await apiGenerateSignal(selectedSymbol.value, skipAgents);
    currentSignal.value = res.data;
  } catch (e) {
    error.value = e.response?.data?.error || "Signal generation failed";
  } finally {
    generating.value = false;
  }
}

onMounted(loadMarkets);
</script>

<style scoped>
.dashboard { display: flex; flex-direction: column; gap: 24px; }

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.page-header h1 { font-size: 18px; color: var(--accent); }

.btn-refresh {
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text-muted);
  padding: 6px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-family: var(--font);
  font-size: 12px;
  transition: all 0.2s;
}

.btn-refresh:hover { border-color: var(--accent); color: var(--accent); }

.error-banner {
  background: rgba(244, 63, 94, 0.1);
  border: 1px solid var(--short);
  color: var(--short);
  padding: 10px 16px;
  border-radius: 6px;
  font-size: 12px;
}

.market-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 12px;
}

.market-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.market-card:hover { border-color: var(--accent); }
.market-card.selected { border-color: var(--accent2); }

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.symbol { font-size: 13px; font-weight: 700; color: var(--text); }
.price { font-size: 13px; color: var(--accent2); }

.card-stats { display: flex; flex-direction: column; gap: 4px; }
.stat { display: flex; justify-content: space-between; font-size: 11px; }
.stat-label { color: var(--text-muted); }
.positive { color: var(--long); }
.negative { color: var(--short); }

.signal-panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 20px;
}

.signal-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.signal-panel-header h2 { font-size: 14px; color: var(--text); }

.signal-actions { display: flex; gap: 8px; }

.btn-signal {
  background: var(--accent);
  border: none;
  color: white;
  padding: 7px 14px;
  border-radius: 6px;
  cursor: pointer;
  font-family: var(--font);
  font-size: 12px;
  transition: opacity 0.2s;
}

.btn-signal:hover { opacity: 0.85; }
.btn-signal:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-agents { background: var(--accent2); color: #000; }

.generating-state {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--text-muted);
  padding: 20px 0;
}

.pulse { animation: pulse 1s ease-in-out infinite; }

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}
</style>

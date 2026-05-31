<template>
  <div class="signal-card" :class="dirClass">
    <div class="signal-header">
      <div class="signal-direction">
        <span class="dir-badge">{{ signal.direction }}</span>
        <span class="symbol">{{ signal.symbol }}</span>
      </div>
      <div class="signal-meta">
        <span class="confidence">{{ (signal.confidence * 100).toFixed(0) }}% conf</span>
        <span class="timeframe">{{ signal.timeframe }}</span>
        <span class="time">{{ formatTime(signal.created_at) }}</span>
      </div>
    </div>

    <div class="signal-thesis">{{ signal.thesis }}</div>

    <div class="signal-stats">
      <div class="stat-row">
        <div class="stat">
          <span class="slabel">Price</span>
          <span class="sval">${{ formatPrice(signal.price) }}</span>
        </div>
        <div class="stat">
          <span class="slabel">Regime</span>
          <span class="sval">{{ signal.regime }}</span>
        </div>
        <div class="stat">
          <span class="slabel">Funding 8h</span>
          <span class="sval" :class="signal.funding_rate_8h > 0 ? 'pos' : 'neg'">
            {{ (signal.funding_rate_8h * 100).toFixed(4) }}%
          </span>
        </div>
        <div class="stat">
          <span class="slabel">OI Imb</span>
          <span class="sval" :class="signal.oi_imbalance > 0 ? 'pos' : 'neg'">
            {{ (signal.oi_imbalance * 100).toFixed(1) }}%
          </span>
        </div>
      </div>
      <div class="stat-row">
        <div class="stat">
          <span class="slabel">Agent Consensus</span>
          <span class="sval" :class="agentDirClass(signal.agent_consensus)">
            {{ signal.agent_consensus }} ({{ (signal.agent_confidence * 100).toFixed(0) }}%)
          </span>
        </div>
      </div>
    </div>

    <div v-if="signal.risks?.length" class="signal-risks">
      <div class="risks-label">Risks</div>
      <ul>
        <li v-for="risk in signal.risks" :key="risk">{{ risk }}</li>
      </ul>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({ signal: { type: Object, required: true } });

const dirClass = {
  "dir-long": props.signal.direction === "LONG",
  "dir-short": props.signal.direction === "SHORT",
  "dir-neutral": props.signal.direction === "NEUTRAL",
};

const agentDirClass = (dir) => ({
  pos: dir === "LONG",
  neg: dir === "SHORT",
});

const formatPrice = (p) =>
  p >= 1000 ? p.toLocaleString("en", { maximumFractionDigits: 0 }) : p?.toFixed(4) ?? "—";

const formatTime = (iso) => {
  try { return new Date(iso).toLocaleTimeString(); } catch { return ""; }
};
</script>

<style scoped>
.signal-card {
  border-radius: 8px;
  border: 1px solid var(--border);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.dir-long { border-left: 3px solid var(--long); }
.dir-short { border-left: 3px solid var(--short); }
.dir-neutral { border-left: 3px solid var(--neutral); }

.signal-header { display: flex; justify-content: space-between; align-items: center; }
.signal-direction { display: flex; align-items: center; gap: 10px; }

.dir-badge {
  font-size: 11px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 4px;
  letter-spacing: 1px;
}

.dir-long .dir-badge { background: rgba(20, 241, 149, 0.15); color: var(--long); }
.dir-short .dir-badge { background: rgba(244, 63, 94, 0.15); color: var(--short); }
.dir-neutral .dir-badge { background: rgba(100, 116, 139, 0.15); color: var(--neutral); }

.symbol { font-size: 14px; font-weight: 700; }

.signal-meta { display: flex; gap: 12px; align-items: center; font-size: 11px; color: var(--text-muted); }
.confidence { color: var(--accent2); }

.signal-thesis { font-size: 12px; line-height: 1.7; color: var(--text); }

.signal-stats { display: flex; flex-direction: column; gap: 6px; }
.stat-row { display: flex; gap: 20px; flex-wrap: wrap; }
.stat { display: flex; flex-direction: column; gap: 2px; }
.slabel { font-size: 10px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }
.sval { font-size: 12px; }
.pos { color: var(--long); }
.neg { color: var(--short); }

.signal-risks { font-size: 11px; }
.risks-label { color: var(--text-muted); margin-bottom: 4px; text-transform: uppercase; font-size: 10px; letter-spacing: 0.5px; }
.signal-risks ul { list-style: none; display: flex; flex-direction: column; gap: 3px; }
.signal-risks li::before { content: "⚠ "; color: var(--short); }
</style>

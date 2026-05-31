<template>
  <div class="terminal-view">
    <div class="terminal-header">
      <span class="terminal-title">⚡ Perpcraft Agent Terminal</span>
      <span class="terminal-status">{{ status }}</span>
    </div>

    <div class="terminal-body" ref="terminalEl">
      <div v-for="(line, i) in output" :key="i" class="terminal-line" :class="line.type">
        <span class="ts">{{ line.ts }}</span>
        <span class="msg">{{ line.msg }}</span>
      </div>
    </div>

    <div class="terminal-input-row">
      <span class="prompt">perpcraft $</span>
      <input
        v-model="command"
        class="terminal-input"
        placeholder="signal SOL-PERP | agents SOL-PERP | markets | help"
        @keydown.enter="runCommand"
        :disabled="running"
        autofocus
      />
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from "vue";
import { getMarkets } from "@/api/market.js";
import { generateSignal, simulate } from "@/api/agent.js";

const output = ref([]);
const command = ref("");
const running = ref(false);
const status = ref("idle");
const terminalEl = ref(null);

function log(msg, type = "info") {
  const ts = new Date().toLocaleTimeString();
  output.value.push({ msg, type, ts });
  nextTick(() => {
    if (terminalEl.value) terminalEl.value.scrollTop = terminalEl.value.scrollHeight;
  });
}

async function runCommand() {
  const cmd = command.value.trim();
  if (!cmd) return;
  command.value = "";
  log(`> ${cmd}`, "cmd");

  const parts = cmd.split(/\s+/);
  const verb = parts[0].toLowerCase();
  const arg = parts[1]?.toUpperCase();

  running.value = true;
  status.value = "running";

  try {
    if (verb === "help") {
      log("Commands:", "info");
      log("  signal <SYMBOL>    — generate LLM signal (quick)", "info");
      log("  agents <SYMBOL>    — run multi-agent debate + signal", "info");
      log("  markets            — list all markets", "info");
      log("  clear              — clear terminal", "info");
    } else if (verb === "clear") {
      output.value = [];
    } else if (verb === "markets") {
      log("Fetching markets...", "info");
      const res = await getMarkets();
      for (const m of res.data.markets) {
        log(
          `${m.symbol.padEnd(12)} $${m.price?.toFixed(2)?.padStart(10)}  ` +
          `funding=${(m.funding_rate_8h * 100).toFixed(4)}%  ` +
          `OI_imb=${(m.oi_imbalance * 100).toFixed(1)}%`,
          "data"
        );
      }
    } else if (verb === "signal" && arg) {
      log(`Generating signal for ${arg}...`, "info");
      const res = await generateSignal(arg, true);
      const s = res.data;
      log(`DIRECTION : ${s.direction}`, s.direction === "LONG" ? "long" : s.direction === "SHORT" ? "short" : "info");
      log(`CONFIDENCE: ${(s.confidence * 100).toFixed(0)}%`, "data");
      log(`TIMEFRAME : ${s.timeframe}`, "data");
      log(`REGIME    : ${s.regime}`, "data");
      log(`THESIS    : ${s.thesis}`, "info");
      if (s.risks?.length) {
        for (const r of s.risks) log(`  ⚠ ${r}`, "warn");
      }
    } else if (verb === "agents" && arg) {
      log(`Running multi-agent debate for ${arg}...`, "info");
      log("Spawning agents: [Whale] [Retail] [Market Maker] [Quant]", "info");
      const res = await simulate(arg);
      const d = res.data;
      for (const op of d.opinions) {
        const cls = op.direction === "LONG" ? "long" : op.direction === "SHORT" ? "short" : "info";
        log(`[${op.persona.padEnd(14)}] ${op.direction} ${(op.confidence * 100).toFixed(0)}%  —  ${op.reasoning?.slice(0, 80)}`, cls);
      }
      log(`CONSENSUS: ${d.consensus_direction} (${(d.consensus_confidence * 100).toFixed(0)}%)`, "data");
    } else {
      log(`Unknown command: ${verb}. Type 'help' for available commands.`, "error");
    }
  } catch (e) {
    log(`Error: ${e.response?.data?.error || e.message}`, "error");
  } finally {
    running.value = false;
    status.value = "idle";
  }
}
</script>

<style scoped>
.terminal-view {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 120px);
  background: #050508;
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
  font-family: var(--font);
}

.terminal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 16px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  font-size: 12px;
}

.terminal-title { color: var(--accent); font-weight: 700; }
.terminal-status { color: var(--text-muted); font-size: 11px; }

.terminal-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.terminal-line {
  display: flex;
  gap: 12px;
  font-size: 12px;
  line-height: 1.5;
}

.ts { color: #3d3d5c; min-width: 80px; flex-shrink: 0; }
.msg { color: var(--text); white-space: pre-wrap; word-break: break-word; }

.terminal-line.cmd .msg { color: var(--accent2); }
.terminal-line.error .msg { color: var(--short); }
.terminal-line.warn .msg { color: #f59e0b; }
.terminal-line.data .msg { color: #94a3b8; }
.terminal-line.long .msg { color: var(--long); }
.terminal-line.short .msg { color: var(--short); }

.terminal-input-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  border-top: 1px solid var(--border);
  background: var(--surface);
}

.prompt { color: var(--accent); font-size: 12px; white-space: nowrap; }

.terminal-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: var(--text);
  font-family: var(--font);
  font-size: 12px;
  caret-color: var(--accent2);
}

.terminal-input::placeholder { color: #2d2d44; }
</style>

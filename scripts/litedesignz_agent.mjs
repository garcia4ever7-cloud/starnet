// node scripts/litedesignz_agent.mjs <agentId> <promptFile> <outDir> [--provider P --model M] [--limit-usd 0.01]
// One REAL StarNet agent run through POST /api/run, the shape the StarNet page sends: isTask:true and the agent's own
// roster `system` (without them the run has no tools and no dossier — memory feedback_api_run_needs_istask). The
// agent's saved provider/model are used unless --provider/--model override THIS run only (nothing saved changes).
// Spend watchdog: sums agent.cost over the stream (lead and any worker) and aborts past --limit-usd (default $0.01;
// the station cancels a run whose client disconnects). Writes <outDir>/<agentId>.ndjson (the stream),
// <agentId>.final.md (the agent's last reply text) and <agentId>.summary.json (tool calls/results, cost, end event).
// A run counts as real only with agent.tool_call AND agent.tool_result events. Token from env (never printed).
import fs from 'node:fs';
import path from 'node:path';
const argv = process.argv.slice(2);
const opt = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d);
const [agentId, promptFile, outDir] = argv;
const W = path.join(process.env.HOME, '.local/share/StarNet/workspaces');
const roster = JSON.parse(fs.readFileSync(path.join(W, 'agent.roster.json'), 'utf8')).agents;
const me = roster.find((a) => a.agentId === agentId);
if (!me) { console.error('no such agent', agentId); process.exit(2); }
const provider = opt('--provider', me.provider), model = opt('--model', me.model);
const limit = Number(opt('--limit-usd', '0.01'));
fs.mkdirSync(outDir, { recursive: true });
const body = { agentId, provider, model, isTask: true, system: me.system,
  messages: [{ role: 'user', content: fs.readFileSync(promptFile, 'utf8') }] };
const ac = new AbortController();
const w = fs.createWriteStream(path.join(outDir, agentId + '.ndjson'));
let spent = 0, ended = null, aborted = false, buf = '', text = '', calls = [], results = [];
const t0 = Date.now();
try {
  const r = await fetch('http://127.0.0.1:8787/api/run', { method: 'POST', signal: ac.signal,
    headers: { 'Content-Type': 'application/json', 'x-starnet-token': process.env.STARNET_API_TOKEN, Origin: 'http://127.0.0.1:8787' },
    body: JSON.stringify(body) });
  console.log(agentId, provider + '/' + model, 'HTTP', r.status);
  for await (const chunk of r.body) {
    const s = Buffer.from(chunk).toString('utf8'); w.write(s); buf += s;
    let i; while ((i = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, i); buf = buf.slice(i + 1); if (!line.trim()) continue;
      let e; try { e = JSON.parse(line); } catch (_) { continue; }
      const p = e.payload || {};
      if (e.name === 'agent.cost' && Number.isFinite(Number(p.usd))) {
        spent += Number(p.usd);
        if (spent > limit && !aborted) { aborted = true; console.log('WATCHDOG: $' + spent.toFixed(4) + ' > $' + limit + ' — aborting'); ac.abort(); }
      }
      if (e.name === 'agent.tool_call') { calls.push(p.name); console.log('  tool', p.agentId, p.name); }
      if (e.name === 'agent.tool_result') results.push({ name: p.name, ok: p.ok !== false && !p.isError });
      // the reply streams as agent.token {delta} (read from a real stream 2026-12-21); a new turn's tokens replace the old
      if (e.name === 'agent.token' && p.agentId === agentId && typeof p.delta === 'string') text += p.delta;
      if (e.name === 'agent.tool_call' && p.agentId === agentId) text = '';
      if (e.name === 'agent.run.end' && p.agentId === agentId && !p.parentRunId) { ended = p; }
    }
  }
} catch (err) { if (!aborted) console.log('stream error', String((err && err.message) || err)); }
w.end();
fs.writeFileSync(path.join(outDir, agentId + '.final.md'), text);
const summary = { agentId, provider, model, calls, results, toolResultsOk: results.filter((r) => r.ok).length, spentUsd: spent,
  end: ended && { reason: ended.reason, turns: ended.turns, usd: ended.usd, runId: ended.runId }, seconds: Math.round((Date.now() - t0) / 1000), aborted };
fs.writeFileSync(path.join(outDir, agentId + '.summary.json'), JSON.stringify(summary, null, 1));
console.log('END', JSON.stringify(summary));

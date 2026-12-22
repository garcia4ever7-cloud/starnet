#!/usr/bin/env node
// routine_grant_check.mjs — READ-ONLY. For every routine that holds unattended grants, says whether the grant will still hold
// at its next fire: the stored grantDrive (d1:<model+provider>:<endpoint>:<instructions digest>) vs what the routine resolves to
// now. Recomputes parts 2 and 4 with the live tree's own sidecar/granted-context.js; part 3 (endpoint) is shown, not recomputed.
// Written 2026-12-22 after the chain ebc4f07d re-grant check (handoff.md CURRENT STATE). Changes nothing, calls no network.
//   node ~/starnet/scripts/routine_grant_check.mjs [--json] [--out FILE]
// Exit 0 = every granted routine holds; 1 = at least one will run WITHOUT its grants (owner re-grants in SCHEDULES); 2 = unreadable.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';

const HOME = process.env.HOME;
const LIVE = process.env.STARNET_DIR || path.join(HOME, 'starnet-next');
const W = process.env.SKYNET_WORKSPACES || path.join(HOME, '.local/share/StarNet/workspaces');
const args = process.argv.slice(2);
const asJson = args.includes('--json');
const outIdx = args.indexOf('--out');
const outFile = outIdx >= 0 ? args[outIdx + 1] : null;

const require = createRequire(import.meta.url);
let GC;
try { GC = require(path.join(LIVE, 'sidecar/granted-context.js')); } catch (e) { console.error('cannot load granted-context.js from ' + LIVE + ': ' + e.message); process.exit(2); }

const sha32 = s => crypto.createHash('sha256').update(String(s)).digest('hex').slice(0, 32);
const readJson = f => JSON.parse(fs.readFileSync(path.join(W, f), 'utf8'));
let jobs, roster, arm;
try {
  const cj = readJson('cron.jobs.json'); jobs = Array.isArray(cj) ? cj : (cj.jobs || []);
  roster = readJson('agent.roster.json').agents || [];
} catch (e) { console.error('cannot read workspace files in ' + W + ': ' + e.message); process.exit(2); }
try { arm = readJson('.production-arm.json'); } catch (_) { arm = null; }

const rows = [];
for (const j of jobs) {
  const grants = Array.isArray(j.unattendedGrants) ? j.unattendedGrants : [];
  if (!grants.length || j.noAgent === true) continue;
  const r = { id: j.id, name: j.name, enabled: !!j.enabled, nextRunAt: j.nextRunAt || null, grants, verdict: 'HOLDS', why: [] };
  const stamp = String(j.grantDrive || '');
  const parts = stamp.split(':');
  if (!/^d1:[0-9a-f]{32}:(?:[0-9a-f]{32}|-)(?::[0-9a-f]{32})?$/.test(stamp)) { r.verdict = 'LAPSED'; r.why.push('no valid grantDrive stamp (never confirmed at the desk)'); rows.push(r); continue; }
  // part 2: model + provider (only checkable when the routine pins both; otherwise it follows its agent / the station default)
  if (j.provider && j.model) {
    const pm = sha32(JSON.stringify([String(j.provider).trim().toLowerCase(), String(j.model).trim()]));
    if (pm !== parts[1]) { r.verdict = 'LAPSED'; r.why.push('model/provider ' + j.provider + '/' + j.model + ' is not the one the grant was given for'); }
  } else r.why.push('routine pins no model: part 2 not checked (follows its agent)');
  r.endpointPart = parts[2];
  // part 4: the agent's instructions (+ the routine's skills)
  const skillNames = (Array.isArray(j.skills) ? j.skills : []).length;
  const invokes = /(^|\s)\/[a-z][\w-]+/m.test(String(j.prompt || ''));
  const ag = roster.find(a => a.agentId === String(j.agentId || 'agent'));
  if (!ag) { r.verdict = 'UNKNOWN'; r.why.push('agent ' + j.agentId + ' not in the roster'); }
  else if (skillNames || invokes) { r.why.push('routine loads skills: part 4 not recomputed offline (UNKNOWN for skills)'); if (r.verdict === 'HOLDS') r.verdict = 'UNKNOWN'; }
  else {
    const now = GC.instructionsDigest(GC.instructionsOf(ag.system), []);
    r.instructionsNow = now.slice(0, 8); r.instructionsGranted = (parts[3] || '').slice(0, 8);
    if (!parts[3]) { r.verdict = 'LAPSED'; r.why.push('instructions never confirmed with the grant'); }
    else if (parts[3] !== now) { r.verdict = 'LAPSED'; r.why.push('the agent\'s instructions changed since the grant (' + parts[3].slice(0, 8) + ' -> ' + now.slice(0, 8) + ')'); }
  }
  rows.push(r);
}

const report = { checkedAt: new Date().toISOString(), armed: !!(arm && arm.armed), routines: rows };
const lapsed = rows.some(r => r.verdict === 'LAPSED');
let text = 'Routine grant check ' + report.checkedAt + ' (production ' + (report.armed ? 'ARMED' : 'DISARMED') + ')\n';
for (const r of rows) {
  text += '- ' + r.verdict + '  ' + r.id.slice(0, 8) + ' "' + r.name + '" enabled=' + r.enabled + ' next=' + r.nextRunAt +
    ' grants=' + r.grants.join(',') + (r.instructionsNow ? ' instructions ' + r.instructionsGranted + '/' + r.instructionsNow : '') + '\n';
  for (const w of r.why) text += '    ' + w + '\n';
}
if (!rows.length) text += '- no routine holds unattended grants\n';
if (lapsed) text += 'ACTION (owner): SCHEDULES -> the routine -> EDIT TASK -> change one word -> SAVE CHANGES -> "Keep allowing" -> desk code from the sidecar log.\n';
const out = asJson ? JSON.stringify(report, null, 1) : text;
if (outFile) fs.writeFileSync(outFile, out);
process.stdout.write(out + (asJson ? '\n' : ''));
process.exit(lapsed ? 1 : 0);

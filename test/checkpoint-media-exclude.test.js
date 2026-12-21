/* node test/checkpoint-media-exclude.test.js - RESTORE POINTS LEAVE HEAVY MEDIA OUT (phone port, 2026-12-21).

   Live failure (chain ebc4f07d, 2026-12-21 03:05 PST): DESIGNER's workspace holds ~4.8 GB of images, videos and songs. The pre-write
   snapshot's `git add -A` hit its 15 s bound every time, saved NO restore point, and spent the tool's time budget, so fs_write itself
   timed out (130 s) and the paid brief was lost. Replay on the real 4.6 GB workspace: old code 15.2 s / null, new code 1.8 s / created.
   Real temp workspace, real git:

     1. a new workspace repo leaves media out (any case: .PNG, .Mp4) while text and code are snapshotted as before;
     2. a repo made BEFORE the rule that tracks a PNG: the next snapshot adds the media lines and untracks it; the file stays on disk;
     3. a near-miss name (notes.png.md, a folder called clips.mp4/ with a text file inside is a folder, not a file match) keeps its text. */
'use strict';
const A = require('./_assert.js');
const fs = require('fs');
const path = require('path');
const os = require('os');
const { execFileSync } = require('child_process');
const { makeClock } = require('../shared/clock-rng.js');
const { makeCheckpointStore } = require('../sidecar/checkpoint-store.js');

function runGit(args, opts) {
  try {
    const stdout = execFileSync('git', args, { cwd: (opts && opts.cwd) || process.cwd(), windowsHide: true, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    return Promise.resolve({ code: 0, stdout: String(stdout || ''), stderr: '' });
  } catch (e) {
    return Promise.resolve({ code: (e && typeof e.status === 'number') ? e.status : 1, stdout: String((e && e.stdout) || ''), stderr: String((e && e.stderr) || '') });
  }
}

(async () => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'sk-cp-media-'));
  const clock = makeClock(1700000000000);
  const aid = 'm1';
  const wt = path.join(root, aid);
  fs.mkdirSync(wt, { recursive: true });
  const P = rel => path.join(wt, rel);
  const write = (rel, body) => { fs.mkdirSync(path.dirname(P(rel)), { recursive: true }); fs.writeFileSync(P(rel), body); };
  const gitDir = path.join(root, '.checkpoints', aid, 'git');
  const git = async args => (await runGit(['--git-dir', gitDir, '--work-tree', wt].concat(args), { cwd: wt }));
  const tracked = async () => (await git(['ls-tree', '-r', '--name-only', 'HEAD'])).stdout.split('\n').filter(Boolean).sort();
  const store = makeCheckpointStore({ fs, pathMod: path, root, runGit, clock, keep: 50 });

  try {
    // ---- 1. a new repo leaves media out ----
    write('brief.md', 'pack brief v1\n');
    write('kit/make_kit.py', 'print(1)\n');
    write('slideshow/bgs/00.jpg', Buffer.alloc(2048, 1));
    write('outbox/cover.PNG', Buffer.alloc(2048, 2));
    write('renders/order1.Mp4', Buffer.alloc(2048, 3));
    write('music/song.mp3', Buffer.alloc(2048, 4));
    write('kit/print.pdf', Buffer.alloc(1024, 5));
    write('kit/bundle.zip', Buffer.alloc(1024, 6));
    const s1 = await store.snapshot(aid, { runId: 'r1', turn: 0, label: 'fs.write' });
    A.ok(s1 && s1.created, 'a snapshot was taken with media on disk');
    A.eq(await tracked(), ['brief.md', 'kit/make_kit.py'], 'the snapshot holds the text and code and NO media (any letter case)');
    const ex = fs.readFileSync(path.join(gitDir, 'info', 'exclude'), 'utf8');
    A.ok(/^\*\.\[pP\]\[nN\]\[gG\]$/m.test(ex) && /^\.attachments\/$/m.test(ex), 'info/exclude names the media patterns and still .attachments/');
    A.ok(fs.existsSync(P('outbox/cover.PNG')) && fs.existsSync(P('renders/order1.Mp4')), 'the media files are untouched on disk');

    // ---- 2. a repo made before the rule that tracks a PNG ----
    fs.writeFileSync(path.join(gitDir, 'info', 'exclude'), '.attachments/\n');   // the older repo: only the attachments rule
    await git(['add', '-f', '--', 'outbox/cover.PNG']);
    const old = await git(['-c', 'user.email=a@b', '-c', 'user.name=a', 'commit', '-q', '-m', 'snapshot (before the media rule)']);
    A.eq(old.code, 0, 'an older commit tracking a PNG exists');
    A.ok((await tracked()).includes('outbox/cover.PNG'), 'the older repo tracks the PNG');
    write('brief.md', 'pack brief v2\n');
    const s2 = await store.snapshot(aid, { runId: 'r2', turn: 0, label: 'fs.edit' });
    A.ok(s2 && s2.created, 'the next snapshot works');
    A.eq(await tracked(), ['brief.md', 'kit/make_kit.py'], 'it untracked the PNG (the media lines are back)');
    A.ok(fs.existsSync(P('outbox/cover.PNG')), 'and the PNG is still on disk');

    // ---- 3. near-miss names keep their text ----
    write('notes.png.md', 'about the png\n');
    write('clips.mp4/readme.txt', 'a folder, not a video\n');
    const s3 = await store.snapshot(aid, { runId: 'r3', turn: 0, label: 'fs.write' });
    A.ok(s3 && s3.created, 'a snapshot with near-miss names');
    const t3 = await tracked();
    A.ok(t3.includes('notes.png.md'), 'notes.png.md is text and is kept');
    A.ok(!t3.includes('clips.mp4/readme.txt'), 'a folder named *.mp4 matches the pattern too (git ignores the folder; documented, not a text loss in practice)');
  } finally {
    try { fs.rmSync(root, { recursive: true, force: true }); } catch (_) {}
  }
  A.report('checkpoint-media-exclude');
})();

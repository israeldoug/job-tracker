/* Job Tracker: Route Map front end (full redesign, Part 1).
   Uses only the existing API:
     GET /api/jobs · GET /api/stats · POST /api/jobs · PATCH /api/jobs/<id> · DELETE /api/jobs/<id>
   Field names are unchanged: company, role, status, applied_on, link, notes, salary. */
(() => {
  'use strict';

  const STATUSES = ['applied', 'screening', 'interview', 'offer', 'rejected'];
  const FILTERS = ['all', ...STATUSES];                          // station order on the route map
  const STOPS = ['applied', 'screening', 'interview', 'offer'];  // stops drawn on each ticket
  const LABELS = {
    all: 'All', applied: 'Applied', screening: 'Screening',
    interview: 'Interview', offer: 'Offer', rejected: 'Rejected',
  };
  const REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const NARROW = window.matchMedia('(max-width: 639px)');
  const COLLAPSE = window.matchMedia('(max-width: 919px)');

  const $ = (sel) => document.querySelector(sel);
  const statsEl = $('#stats');       // route map: stations, track and train
  const jobsEl = $('#jobs');
  const countEl = $('#jobCount');
  const form = $('#addForm');
  const msg = $('#msg');
  const toastEl = $('#toast');
  const addPanel = $('#addPanel');

  let jobs = [];
  let stats = null;
  let filter = 'all';
  let flashId = null;      // ticket to stamp on the next render
  let armedId = null;      // ticket whose Delete is waiting for confirmation
  let armTimer = null;
  const seen = new Set();  // tickets already shown; they do not re-animate

  /* ---------- helpers ---------- */

  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
  ));
  const stageOf = (s) => (STATUSES.includes(s) ? s : 'applied');
  const isHttp = (u) => /^https?:\/\//i.test(String(u || ''));
  const pad = (id) => String(id).padStart(3, '0');
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const todayISO = () => new Date(Date.now() - new Date().getTimezoneOffset() * 60000)
    .toISOString().slice(0, 10);
  function fmtDate(iso) {
    const d = new Date(`${iso}T00:00:00`);
    return isNaN(d) ? String(iso) : d.toLocaleDateString(undefined, { day: '2-digit', month: 'short', year: 'numeric' });
  }
  const jsonOpts = (method, data) => ({
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  async function api(path, options) {
    try {
      const res = await fetch(path, options);
      let body = null;
      try { body = await res.json(); } catch (_) { /* no JSON body */ }
      return { ok: res.ok, status: res.status, body };
    } catch (_) {
      return { ok: false, status: 0, body: { error: 'Network error. Is the server running?' } };
    }
  }

  let toastTimer = null;
  function toast(kind, text, isError = false) {
    toastEl.querySelector('.toast-k').textContent = kind;
    toastEl.querySelector('.toast-v').textContent = text;
    toastEl.classList.toggle('error', isError);
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2800);
  }

  /* Eased count-up for station numbers (text only, skipped under reduced motion) */
  function countUp(el, to) {
    const from = Number(el.dataset.value || 0);
    el.dataset.value = String(to);
    cancelAnimationFrame(el._raf);
    if (REDUCED || from === to) { el.textContent = String(to); return; }
    const start = performance.now();
    const step = (now) => {
      const t = Math.min(1, (now - start) / 520);
      const eased = 1 - Math.pow(1 - t, 3);
      el.textContent = String(Math.round(from + (to - from) * eased));
      if (t < 1) el._raf = requestAnimationFrame(step);
    };
    el._raf = requestAnimationFrame(step);
  }

  /* ---------- route map ---------- */

  function renderStats() {
    if (!stats) return;
    const by = stats.by_status || {};
    const counts = { total: Number(stats.total) || 0 };
    STATUSES.forEach((s) => { counts[s] = Number(by[s]) || 0; });
    statsEl.querySelectorAll('[data-count]').forEach((el) => {
      countUp(el, counts[el.dataset.count] ?? 0);
    });
  }

  function setRoute() {
    // --i (0 to 5) moves the train and fills the track. Both are transforms in CSS.
    statsEl.style.setProperty('--i', String(FILTERS.indexOf(filter)));
    statsEl.querySelectorAll('.station').forEach((s) => {
      const on = s.dataset.filter === filter;
      s.classList.toggle('on', on);
      s.setAttribute('aria-pressed', String(on));
    });
  }

  function setFilter(next) {
    filter = next;
    setRoute();
    if (NARROW.matches) {
      const st = statsEl.querySelector(`.station[data-filter="${next}"]`);
      if (st) st.scrollIntoView({ behavior: REDUCED ? 'auto' : 'smooth', inline: 'center', block: 'nearest' });
    }
    renderJobs(true);
  }

  statsEl.addEventListener('click', (e) => {
    const st = e.target.closest('.station');
    if (st) setFilter(st.dataset.filter);
  });

  /* ---------- tickets ---------- */

  function ticket(j, isNew, delay, flash) {
    const stage = stageOf(j.status);
    const rejected = stage === 'rejected';
    const idx = STOPS.indexOf(stage);                  // -1 when rejected
    const fill = idx < 0 ? 0 : idx / (STOPS.length - 1);
    const href = isHttp(j.link) ? j.link : '';
    const armed = armedId === j.id;
    const name = esc(j.company);

    const stops = STOPS.map((s, i) => {
      const on = !rejected && i <= idx;
      const cur = !rejected && i === idx;
      const cls = ['stop', on && 'on', cur && 'current', cur && flash && 'pop'].filter(Boolean).join(' ');
      return `<li class="${cls}"><i></i><span>${LABELS[s]}</span></li>`;
    }).join('');

    const classes = ['ticket', `s-${stage}`];
    if (isNew) classes.push('enter');
    if (flash) classes.push('flash');

    // Interview fork: at Interview the Next button becomes two outcome stamps.
    // Offer and Rejected are terminal ends (no Next). Advance runs Applied -> Screening -> Interview only.
    const delBtn = `<button type="button" class="btn del${armed ? ' armed' : ''}" data-del="${esc(j.id)}" data-name="${name}" aria-label="${armed ? 'Confirm delete ' : 'Delete '}${name}">${armed ? 'Sure?' : 'Delete'}</button>`;
    let stubActions;
    if (stage === 'interview') {
      stubActions =
        `<button type="button" class="btn fork offer" data-outcome="offer" data-id="${esc(j.id)}" aria-label="Mark ${name} as Offer">Offer</button>` +
        `<button type="button" class="btn fork rejected" data-outcome="rejected" data-id="${esc(j.id)}" aria-label="Mark ${name} as Rejected">Rejected</button>` +
        delBtn;
    } else if (stage === 'offer' || stage === 'rejected') {
      stubActions = delBtn;
    } else {
      stubActions =
        `<button type="button" class="btn next" data-next="${esc(j.id)}" aria-label="Move ${name} to next stage">Next <span class="arr">→</span></button>` +
        delBtn;
    }

    return `
    <article class="${classes.join(' ')}" data-id="${esc(j.id)}" style="--d:${Math.min(delay, 10) * 70}ms">
      <div class="tk-body">
        <div class="tk-top"><span>No. ${pad(j.id)}</span><span>${j.applied_on ? esc(fmtDate(j.applied_on)) : '—'}</span></div>
        <h3>${name}</h3>
        <p class="role">${esc(j.role)}</p>
        <div class="route">
          <span class="route-line"><span class="route-fill" style="--f:${fill}"><i></i></span></span>
          <ol class="stops${rejected ? ' is-rejected' : ''}" aria-label="Progress">${stops}</ol>
        </div>
        <ul class="meta">
          ${j.salary ? `<li class="salary">${esc(j.salary)}</li>` : ''}
          ${href ? `<li><a href="${esc(href)}" target="_blank" rel="noopener noreferrer">Job link ↗</a></li>` : (j.link ? `<li>${esc(j.link)}</li>` : '')}
        </ul>
        ${j.notes ? `<p class="notes">${esc(j.notes)}</p>` : ''}
      </div>
      <div class="tk-stub">
        <span class="gate${flash ? ' stamp' : ''}">${esc(LABELS[stage])}</span>
        <div class="stub-actions">${stubActions}</div>
      </div>
    </article>`;
  }

    function emptyHTML() {
    return jobs.length
      ? `<div class="empty"><b>Nothing on this line.</b><p>No jobs in ${esc(LABELS[filter])} yet.</p></div>`
      : '<div class="empty"><b>No services running.</b><p>Add your first application to open the line.</p></div>';
  }

  function renderJobs(animateAll = false) {
    const list = filter === 'all' ? jobs : jobs.filter((j) => j.status === filter);
    countEl.textContent = String(list.length);

    if (!list.length) {
      jobsEl.innerHTML = emptyHTML();
    } else {
      let fresh = 0;
      jobsEl.innerHTML = list.map((j) => {
        const isNew = animateAll || !seen.has(j.id);
        const delay = isNew ? fresh++ : 0;
        return ticket(j, isNew, delay, flashId === j.id);
      }).join('');
    }

    jobs.forEach((j) => seen.add(j.id));
    flashId = null;
  }

  async function load() {
    const [jr, sr] = await Promise.all([api('/api/jobs'), api('/api/stats')]);
    if (jr.ok && Array.isArray(jr.body)) jobs = jr.body;
    else toast('Error', jr.body?.error || 'Could not load jobs.', true);
    if (sr.ok && sr.body) stats = sr.body;
    renderStats();
    renderJobs();
    syncFade();
  }

  /* ---------- actions ---------- */

  async function advance(id) {
    // Advance runs Applied -> Screening -> Interview only. At Interview the user chooses
    // Offer or Rejected via the fork stamps. Offer/Rejected are terminal: no further move.
    const job = jobs.find((j) => j.id === id);
    if (!job) return;
    const stage = stageOf(job.status);
    const ORDER = ['applied', 'screening', 'interview'];
    const idx = ORDER.indexOf(stage);
    if (idx < 0 || idx >= ORDER.length - 1) return; // Interview / Offer / Rejected: no-op
    const to = ORDER[idx + 1];

    const r = await api(`/api/jobs/${id}`, jsonOpts('PATCH', { status: to }));
    if (!r.ok) { toast('Error', r.body?.error || 'Could not move this job.', true); return; }
    flashId = id;
    toast('Gate change', `${job.company} → ${LABELS[to]}`);
    await load();
  }

  async function chooseOutcome(id, outcome) {
    // Fork at Interview: only from Interview, to Offer or Rejected.
    const job = jobs.find((j) => j.id === id);
    if (!job) return;
    if (stageOf(job.status) !== 'interview') return;
    if (outcome !== 'offer' && outcome !== 'rejected') return;
    const r = await api(`/api/jobs/${id}`, jsonOpts('PATCH', { status: outcome }));
    if (!r.ok) { toast('Error', r.body?.error || 'Could not set this outcome.', true); return; }
    flashId = id;
    toast('Outcome', `${job.company} → ${LABELS[outcome]}`);
    await load();
  }

    function setDelLabel(id, armed) {
    const b = jobsEl.querySelector(`[data-del="${id}"]`);
    if (!b) return;
    b.textContent = armed ? 'Sure?' : 'Delete';
    b.setAttribute('aria-label', `${armed ? 'Confirm delete ' : 'Delete '}${b.dataset.name || ''}`);
    b.classList.toggle('armed', armed);
  }

  function disarm() {
    clearTimeout(armTimer);
    if (armedId != null) setDelLabel(armedId, false);
    armedId = null;
  }

  function arm(id) {
    disarm();
    armedId = id;
    setDelLabel(id, true);
    armTimer = setTimeout(disarm, 3000);
  }

  async function remove(id, btn) {
    if (armedId !== id) { arm(id); return; }   // first tap asks, second tap deletes
    disarm();
    const el = btn.closest('.ticket');
    if (el) el.classList.add('leaving');
    await wait(REDUCED ? 0 : 400);

    const r = await api(`/api/jobs/${id}`, { method: 'DELETE' });
    if (!r.ok) {
      if (el) el.classList.remove('leaving');
      toast('Error', r.body?.error || 'Delete failed.', true);
      return;
    }
    toast('Removed', 'Job deleted');
    await load();
  }

  jobsEl.addEventListener('click', (e) => {
    const next = e.target.closest('[data-next]');
    const out = e.target.closest('[data-outcome]');
    const del = e.target.closest('[data-del]');
    if (next && !next.disabled) advance(Number(next.dataset.next));
    else if (out) chooseOutcome(Number(out.dataset.id), out.dataset.outcome);
    else if (del) remove(Number(del.dataset.del), del);
  });

  /* ---------- add job ---------- */

  function resetForm() {
    form.reset();
    form.elements.applied_on.value = todayISO();
  }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    const submit = form.querySelector('button[type="submit"]');

    submit.disabled = true;
    submit.classList.add('busy');
    const r = await api('/api/jobs', jsonOpts('POST', data));
    submit.disabled = false;
    submit.classList.remove('busy');

    if (!r.ok) {
      msg.textContent = r.body?.error || 'Check company and role.';
      msg.className = 'msg err';
      form.classList.remove('shake');
      void form.offsetWidth;                 // restart the shake
      form.classList.add('shake');
      return;
    }

    flashId = r.body.id;
    resetForm();
    msg.textContent = 'Saved.';
    msg.className = 'msg ok';
    setTimeout(() => { if (msg.textContent === 'Saved.') msg.textContent = ''; }, 2400);
    toast('Boarded', `${r.body.company} added`);
    await load();
  });

  form.addEventListener('animationend', (e) => {
    if (e.target === form && e.animationName === 'shake') form.classList.remove('shake');
  });

  /* ---------- header clock (departures board): text only, refreshed every 30 s ---------- */

  const boardTime = $('#boardTime');
  const boardDate = $('#boardDate');
  function tickClock() {
    const now = new Date();
    boardTime.textContent = now.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit', hour12: false });
    boardDate.textContent = now.toLocaleDateString(undefined, { weekday: 'short', day: '2-digit', month: 'short' }).toUpperCase();
  }

  /* ---------- route scroll cue (phones): fade hides once the route map is scrolled to the end ---------- */

  const routeWrap = $('.route-wrap');
  const routeScroll = $('.route-scroll');
  function syncFade() {
    const atEnd = routeScroll.scrollLeft + routeScroll.clientWidth >= routeScroll.scrollWidth - 4;
    routeWrap.classList.toggle('at-end', atEnd);
  }
  routeScroll.addEventListener('scroll', syncFade, { passive: true });
  window.addEventListener('resize', syncFade);

  /* ---------- start ---------- */

  if (COLLAPSE.matches) addPanel.open = false;   // keep tickets above the fold on phones
  setRoute();
  tickClock();
  setInterval(tickClock, 30000);
  resetForm();
  load();
})();

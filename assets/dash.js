/*
 * A tiny stand-in for the Claude dashboard runtime, so the same chart code runs as a static page.
 * Pages declare their data files with dash.sources({...}); scripts then use
 * dash.data(id), dash.calc(id, {inputs, fn}), dash.draw(name, fn) and dash.onData(fn).
 * Needs d3 v7 on the page.
 */
(function () {
  const sources = {};   // id -> {url, format}
  const state = {};     // id -> {status, data, version}
  const calcs = {};     // id -> {inputs, fn, cache, key}
  const draws = new Map();
  const listeners = [];
  let scheduled = false;
  let started = false;

  function schedule() {
    if (scheduled || !started) return;
    scheduled = true;
    requestAnimationFrame(() => { scheduled = false; render(); });
  }

  function load(id) {
    const src = sources[id];
    state[id] = { status: 'loading', data: [], version: 0 };
    fetch(src.url)
      .then((r) => { if (!r.ok) throw new Error(r.status + ' ' + src.url); return src.format === 'csv' ? r.text() : r.json(); })
      .then((body) => {
        let data = body;
        if (src.format === 'csv') data = d3.csvParse(body);
        else if (body && Array.isArray(body.rows)) data = body.rows;
        state[id] = { status: 'ok', data, version: 1 };
        schedule();
      })
      .catch((err) => { console.error(err); state[id] = { status: 'error', data: [], message: String(err), version: -1 }; schedule(); });
  }

  function version(id) {
    if (calcs[id]) { dash.data(id); return calcs[id].key; }
    return state[id] ? state[id].status + state[id].version : 'none';
  }

  const dash = {
    sources(map) { Object.assign(sources, map); },
    data(id) {
      if (calcs[id]) {
        const c = calcs[id];
        const inputs = c.inputs.map((i) => dash.data(i));
        const bad = inputs.find((x) => x.status !== 'ok');
        if (bad) return { status: bad.status === 'error' ? 'error' : 'loading', data: null };
        const key = c.inputs.map(version).join('|');
        if (c.key !== key) {
          try { c.cache = { status: 'ok', data: c.fn(...inputs.map((x) => x.data)) }; }
          catch (e) { console.error('calc ' + id, e); c.cache = { status: 'error', data: null, message: String(e) }; }
          c.key = key;
        }
        return c.cache;
      }
      if (!sources[id]) return { status: 'missing', data: [] };
      if (!state[id]) load(id);
      return state[id];
    },
    calc(id, spec) { calcs[id] = { inputs: spec.inputs, fn: spec.fn, cache: null, key: null }; },
    draw(name, fn) {
      if (fn === undefined) { runDraw(name); return; }
      const spec = typeof fn === 'function' ? { update: fn } : fn;
      draws.set(name, spec);
      schedule();
    },
    onData(fn) { listeners.push(fn); schedule(); },
    params() { return {}; },
    colors: ['#C2185B', '#7B2CBF', '#FF8A00', '#00A6A6', '#3A86FF', '#8AC926']
  };

  function runDraw(name) {
    const spec = draws.get(name);
    if (!spec) return;
    document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => {
      if (el.closest('[hidden]')) return;
      try {
        if (spec.mount && !el.__dashMade) { el.replaceChildren(); el.__dashMade = spec.mount(el) || true; }
        (spec.update || (() => {}))(el, el.__dashMade);
      } catch (e) { console.error('draw ' + name, e); }
    });
  }

  function render() {
    listeners.forEach((fn) => { try { fn(); } catch (e) { console.error(e); } });
    for (const name of draws.keys()) runDraw(name);
  }

  window.dash = dash;
  function start() {
    started = true;
    schedule();
    let w = window.innerWidth;
    window.addEventListener('resize', () => { if (Math.abs(window.innerWidth - w) > 4) { w = window.innerWidth; schedule(); } });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(start, 0));
  else setTimeout(start, 0);
})();

// Tally counter: a left click or tap adds one, a right click or long press removes one,
// anywhere between the header and the footer.
const KEY = 'aziz-ljus-v1';
const HOLD_MS = 500;
const LINES = ['M12 6v48', 'M26 6v48', 'M40 6v48', 'M54 6v48', 'M2 46L64 14'];
const group = (n) => `<svg viewBox="0 0 66 60"><path d="${LINES.slice(0, n).join('')}"/></svg>`;

const load = () => {
  try {
    const n = Number(localStorage.getItem(KEY));
    return Number.isSafeInteger(n) && n > 0 ? n : 0;
  } catch { return 0; }
};
const save = (n) => { try { localStorage.setItem(KEY, n); } catch { /* storage is blocked */ } };

class AzizLjus extends HTMLElement {
  connectedCallback() {
    const root = this.shadowRoot ?? this.attachShadow({ mode: 'open' });
    root.innerHTML = `
      <style>
        :host{display:block;padding:24px max(16px,4vw)}
        .top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px}
        h1{margin:0;font:700 36px/1.1 "Barlow Condensed","Arial Narrow",sans-serif}
        button{min-height:48px;padding:0 16px;border:0;border-radius:8px;background:#4f5e1c;color:#fff;font:600 18px Barlow,system-ui,sans-serif;cursor:pointer}
        button:focus-visible{outline:3px solid currentColor;outline-offset:3px;outline-color:light-dark(#1a1d10,#f1f3e6)}
        #marks{display:flex;flex-wrap:wrap;gap:24px 28px;margin-top:32px}
        svg{width:88px;height:80px;fill:none;stroke:currentColor;stroke-width:4;stroke-linecap:round}
        #count{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
      </style>
      <div class="top"><h1>Aziz, ljus!</h1><button type="button">Nollställ</button></div>
      <p id="hint">${matchMedia('(pointer: coarse)').matches
        ? 'Tryck för att lägga till ett streck. Håll in för att ta bort ett.'
        : 'Vänsterklicka för att lägga till ett streck. Högerklicka för att ta bort ett.'}</p>
      <div id="marks" aria-hidden="true"></div>
      <span id="count" role="status"></span>`;
    const $ = (id) => root.getElementById(id);
    const button = root.querySelector('button');

    let count = load();
    const render = () => {
      $('marks').innerHTML = group(5).repeat(Math.floor(count / 5)) + (count % 5 ? group(count % 5) : '');
      $('count').textContent = count;
      $('hint').hidden = count > 0;
    };
    const set = (n) => { count = Math.max(0, n); save(count); render(); };
    render();

    // Use the parent, so that the empty space around the app counts too.
    // The styles stop double-tap zoom and text selection while tapping.
    this.area = this.parentElement;
    this.area.style.cssText = 'touch-action:manipulation;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none';
    this.stop = new AbortController();
    const on = (type, fn, target = this.area) => target.addEventListener(type, fn, { signal: this.stop.signal });
    const onButton = (e) => e.composedPath().includes(button);

    // iPhones have no contextmenu event, so a timer finds the long press. Android has both, and
    // `removed` makes sure that one press removes one line and does not add one on release.
    let removed = false, startX, startY;
    const cancelHold = () => clearTimeout(this.hold);
    const remove = () => {
      cancelHold();
      if (removed) return;
      removed = true;
      set(count - 1);
    };
    on('pointerdown', (e) => {
      cancelHold();
      removed = false;
      if (e.pointerType !== 'touch' || !e.isPrimary || onButton(e)) return;
      [startX, startY] = [e.clientX, e.clientY];
      this.hold = setTimeout(remove, HOLD_MS);
    });
    on('pointermove', (e) => { if (Math.hypot(e.clientX - startX, e.clientY - startY) > 10) cancelHold(); });
    on('pointerup', cancelHold);
    on('pointercancel', cancelHold); // the browser took over, for example to scroll
    on('contextmenu', (e) => { e.preventDefault(); if (!onButton(e)) remove(); });
    on('click', (e) => {
      if (onButton(e)) set(0);
      else if (!removed) set(count + 1);
    });

    // Nothing has focus when the page is opened directly, so listen on the document
    on('keydown', (e) => {
      if (e.repeat || (e.key !== ' ' && e.key !== 'Enter') || onButton(e)) return;
      if (e.target !== document.body && !this.area.contains(e.target)) return;
      e.preventDefault();
      set(count + 1);
    }, document);
  }

  disconnectedCallback() {
    this.stop.abort();
    clearTimeout(this.hold);
    this.area.removeAttribute('style');
  }
}
customElements.define('aziz-ljus', AzizLjus);

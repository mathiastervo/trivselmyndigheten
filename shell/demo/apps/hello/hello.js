// The smallest useful app: own styles in Shadow DOM, and cleanup when the shell removes it.
class HelloApp extends HTMLElement {
  connectedCallback() {
    const root = this.shadowRoot ?? this.attachShadow({ mode: 'open' });
    root.innerHTML = `
      <style>:host{display:block;max-width:720px;margin:auto;padding:40px 16px} h1{margin:0}</style>
      <h1>Hej från en app</h1>
      <p>Öppen i <span id="s">0</span> sekunder.</p>`;
    let seconds = 0;
    this.timer = setInterval(() => { root.getElementById('s').textContent = ++seconds; }, 1000);
  }
  disconnectedCallback() {
    clearInterval(this.timer);
    console.log('hello-app cleaned up');
  }
}
customElements.define('hello-app', HelloApp);

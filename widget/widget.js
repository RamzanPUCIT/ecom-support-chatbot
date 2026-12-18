/* Embeddable chat widget. Add to any website (Shopify, WordPress, custom):
   <script src="https://YOUR-SERVER/widget/widget.js" data-api="https://YOUR-SERVER"></script> */
(function () {
  const script = document.currentScript;
  const API = (script && script.dataset.api) || "";
  const history = [];

  const css = `
  #ng-btn{position:fixed;right:24px;bottom:24px;width:60px;height:60px;border-radius:50%;border:0;
    background:#0f766e;color:#fff;font-size:26px;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.25);z-index:9999}
  #ng-box{position:fixed;right:24px;bottom:96px;width:360px;max-width:calc(100vw - 32px);height:520px;
    background:#fff;border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.25);display:none;flex-direction:column;
    overflow:hidden;font-family:system-ui,sans-serif;z-index:9999}
  #ng-head{background:#0f766e;color:#fff;padding:14px 16px;font-weight:600}
  #ng-head small{display:block;font-weight:400;opacity:.85}
  #ng-msgs{flex:1;overflow-y:auto;padding:12px;background:#f8fafc}
  .ng-m{max-width:85%;padding:9px 12px;border-radius:12px;margin:6px 0;font-size:14px;line-height:1.4;white-space:pre-wrap}
  .ng-u{background:#0f766e;color:#fff;margin-left:auto;border-bottom-right-radius:4px}
  .ng-b{background:#fff;border:1px solid #e2e8f0;border-bottom-left-radius:4px}
  .ng-src{font-size:11px;color:#64748b;margin-top:4px}
  .ng-hand{font-size:12px;color:#b45309;margin-top:4px}
  #ng-form{display:flex;border-top:1px solid #e2e8f0}
  #ng-in{flex:1;border:0;padding:12px;font-size:14px;outline:none}
  #ng-send{border:0;background:#0f766e;color:#fff;padding:0 16px;cursor:pointer}`;
  const style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  document.body.insertAdjacentHTML("beforeend", `
    <button id="ng-btn" aria-label="Open chat">💬</button>
    <div id="ng-box" role="dialog" aria-label="Support chat">
      <div id="ng-head">NovaGear Support<small>AI assistant · replies instantly</small></div>
      <div id="ng-msgs"></div>
      <form id="ng-form"><input id="ng-in" placeholder="Ask about orders, shipping, returns..." autocomplete="off">
      <button id="ng-send">Send</button></form>
    </div>`);

  const box = document.getElementById("ng-box"), msgs = document.getElementById("ng-msgs");
  const add = (text, who, extra) => {
    const d = document.createElement("div"); d.className = "ng-m " + who; d.textContent = text;
    if (extra) d.appendChild(extra);
    msgs.appendChild(d); msgs.scrollTop = msgs.scrollHeight; return d;
  };
  document.getElementById("ng-btn").onclick = () => {
    const open = box.style.display === "flex"; box.style.display = open ? "none" : "flex";
    if (!open && !msgs.children.length) add("Hi! 👋 I can help with orders, shipping, returns and products.", "ng-b");
  };
  document.getElementById("ng-form").onsubmit = async (e) => {
    e.preventDefault();
    const input = document.getElementById("ng-in"), text = input.value.trim(); if (!text) return;
    input.value = ""; add(text, "ng-u");
    const typing = add("Typing…", "ng-b");
    try {
      const r = await fetch(API + "/chat", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, history }) });
      const data = await r.json(); typing.remove();
      const extra = document.createElement("div");
      if (data.sources && data.sources.length) { const s = document.createElement("div"); s.className = "ng-src"; s.textContent = "Source: " + data.sources.join(", "); extra.appendChild(s); }
      if (data.handoff) { const h = document.createElement("div"); h.className = "ng-hand"; h.textContent = "↪ Human agent notified"; extra.appendChild(h); }
      add(data.answer, "ng-b", extra);
      history.push({ role: "user", content: text }, { role: "assistant", content: data.answer });
    } catch (err) { typing.textContent = "Sorry, I couldn't connect. Please try again."; }
  };
})();

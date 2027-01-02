// 머리 없는 크롬을 CDP로 조작. 추가 설치 없음 (Node 22 이상)
import fs from "node:fs";
export const sleep = ms => new Promise(r => setTimeout(r, ms));
export async function open(port = 9333) {
  const list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  const ws = new WebSocket(list.find(t => t.type === "page").webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  let id = 0; const wait = new Map(), on = {};
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const [a, b] = wait.get(d.id); wait.delete(d.id); d.error ? b(new Error(JSON.stringify(d.error))) : a(d.result); } else on[d.method]?.(d.params); };
  const send = (method, params = {}) => new Promise((a, b) => { wait.set(++id, [a, b]); ws.send(JSON.stringify({ id, method, params })); });
  const mouse = (type, x, y, o = {}) => send("Input.dispatchMouseEvent", { type, x, y, button: "none", ...o });
  let at = [800, 450];
  const api = { send, on, close: () => ws.close(),
    js: async e => (await send("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true })).result.value,
    shot: async f => fs.writeFileSync(f, Buffer.from((await send("Page.captureScreenshot", { format: "png" })).data, "base64")),
    async move(x, y, n = 20, held = 0) { const [a, b] = at; for (let i = 1; i <= n; i++) { await mouse("mouseMoved", a + (x - a) * i / n, b + (y - b) * i / n, held ? { button: "left", buttons: 1 } : {}); await sleep(20); } at = [x, y]; },
    async down(c = 1) { await mouse("mousePressed", ...at, { button: "left", buttons: 1, clickCount: c }); },
    async up(c = 1) { await mouse("mouseReleased", ...at, { button: "left", clickCount: c }); },
    async click(x, y) { await api.move(x, y); await api.down(); await sleep(60); await api.up(); },
    async dbl(x, y) { await api.move(x, y); for (const c of [1, 2]) { await api.down(c); await sleep(40); await api.up(c); await sleep(60); } },
    async key(key, code, vk, modifiers = 0) { await send("Input.dispatchKeyEvent", { type: "rawKeyDown", key, code, windowsVirtualKeyCode: vk, modifiers }); await sleep(25); await send("Input.dispatchKeyEvent", { type: "keyUp", key, code, windowsVirtualKeyCode: vk, modifiers }); },
    async type(text, gap = 70) { for (const c of text) { const up = c.toUpperCase(), l = /[a-z]/i.test(c);
        const code = l ? "Key" + up : /\d/.test(c) ? "Digit" + c : { " ": "Space", "-": "Minus", "/": "Slash", ".": "Period", "_": "Minus" }[c];
        const sh = /[A-Z_]/.test(c); if (sh) await send("Input.dispatchKeyEvent", { type: "rawKeyDown", key: "Shift", code: "ShiftLeft", windowsVirtualKeyCode: 16, modifiers: 8 });
        await api.key(c, code, l ? up.charCodeAt(0) : c.charCodeAt(0), sh ? 8 : 0);
        if (sh) await send("Input.dispatchKeyEvent", { type: "keyUp", key: "Shift", code: "ShiftLeft", windowsVirtualKeyCode: 16 }); await sleep(gap); } },
    enter: () => api.key("Enter", "Enter", 13),
    hangul: () => api.key("HangulMode", "Lang1", 21) };
  await send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });
  await send("Page.enable"); await send("Runtime.enable");
  return api;
}

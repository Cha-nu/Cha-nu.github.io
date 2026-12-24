// devtrail 대화창의 입력창 버튼이 테두리 밖으로 얼마나 나가는지 잰다.
// 쓰는 법: node input_bar_probe.mjs <Edge 실행 파일> <임시 프로필 폴더> <대화창 주소> [주소 ...]
// 조건: 창 1096x766, '프로젝트 노트'를 연 상태, '수정 + 명령 실행', 답을 받는 중(멈추기 버튼이 보임).
// 출력: [버튼, 입력창 오른쪽 끝에서 나간 거리(px, 음수면 안쪽), 버튼 높이(px)]
import { spawn } from "node:child_process";
const [edge, profile, ...urls] = process.argv.slice(2);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
spawn(edge, ["--headless=new", "--remote-debugging-port=9392", `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" });
let tab;
for (let i = 0; i < 40 && !tab; i++) {
	await wait(300);
	try { tab = (await (await fetch("http://127.0.0.1:9392/json")).json()).find((x) => x.type === "page"); } catch {}
}
const ws = new WebSocket(tab.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0;
const pending = {};
ws.onmessage = (e) => { const m = JSON.parse(e.data); pending[m.id]?.(m.result); };
const cdp = (method, params = {}) => new Promise((r) => { pending[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
const run = async (code) => (await cdp("Runtime.evaluate", { expression: code, returnByValue: true })).result.value;
await cdp("Page.enable");
await cdp("Emulation.setDeviceMetricsOverride", { width: 1096, height: 766, deviceScaleFactor: 1, mobile: false });
for (const url of urls) {
	await cdp("Page.navigate", { url });
	await wait(1800);
	// 0.7.0부터는 칸마다 iframe 하나를 쓴다.
	const page = (code) => run(`(document.querySelector("iframe")?.contentWindow ?? window).eval(${JSON.stringify(code)})`);
	await page(`setMode("auto");togglePanel(true);running=true;$("stop").hidden=false;0`);
	await wait(500);
	console.log(await page(`(()=>{const box=$("box").getBoundingClientRect();return JSON.stringify([...document.querySelectorAll("#bar button,#bar select")].filter(e=>e.offsetParent).map(e=>{const b=e.getBoundingClientRect();return [e.id,Math.round(b.right-box.right),Math.round(b.height)]}))})()`));
}
await cdp("Browser.close");
process.exit();

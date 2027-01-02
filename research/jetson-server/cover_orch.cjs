// Claude 협업 카드의 표지. 프로젝트 하나가 스레드 26개로 나뉘어 세 곳의 Claude로 이어지는 구성도(화면 캡처가 아님).
// 실행: node cover_orch.cjs <출력.png> <PretendardVariable.woff2>
// 스레드 수는 2027-01-03 01:33 목록을 센 값: 젯슨 19, 데스크탑 2, 클라우드 5
const { chromium } = require("playwright"), fs = require("fs");
const [out, font] = process.argv.slice(2);
const X = [220, 640, 1060], n = [["젯슨", 19], ["데스크탑", 2], ["클라우드", 5]];
const t = (x, y, s, c, v, w = 800) => `<text x="${x}" y="${y}" font-size="${s}" fill="${c}" font-weight="${w}" text-anchor="middle">${v}</text>`;
const svg = `<svg width="1280" height="720" xmlns="http://www.w3.org/2000/svg"><rect width="1280" height="720" fill="#fff8ee"/>
<g fill="none" stroke="#e8860c" stroke-width="10">${X.map((x) => `<path d="M640 190V300H${x}V400" stroke-linejoin="round"/>`).join("")}</g>
<rect x="310" y="40" width="660" height="150" rx="30" fill="#1f2328"/>${t(640, 139, 76, "#fff", "Claude 프로젝트")}
<rect x="425" y="245" width="430" height="104" rx="52" fill="#fff" stroke="#e8860c" stroke-width="8"/>${t(640, 319, 62, "#1f2328", "스레드 26개")}
${n.map(([a, b], i) => `<rect x="${X[i] - 190}" y="400" width="380" height="280" rx="30" fill="#fff" stroke="#e8860c" stroke-width="8"/>${t(X[i], 498, 74, "#1f2328", a)}${t(X[i], 630, 116, "#b56200", b)}`).join("")}</svg>`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.setContent(`<style>@font-face{font-family:P;src:url(data:font/woff2;base64,${fs.readFileSync(font).toString("base64")});font-weight:45 920}body{margin:0;font-family:P}svg{display:block}</style>${svg}`);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: out }); await b.close();
})();

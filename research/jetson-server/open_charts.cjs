// [마크 게임 서버] 기획부터 오픈까지 글의 그래프.
// 사용: node open_charts.cjs <출력 폴더> [한글 글꼴 woff2]   (자료: data/open_numbers.json, playwright 필요)
const fs = require("fs"), path = require("path"), { chromium } = require("playwright");
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "data/open_numbers.json"), "utf8"));
const [out, font] = process.argv.slice(2);
const ff = font ? `@font-face{font-family:K;font-weight:100 900;src:url(data:font/woff2;base64,${fs.readFileSync(font).toString("base64")})}` : "";
const css = `${ff}*{box-sizing:border-box;margin:0}body{font:15px K,"Noto Sans CJK KR",sans-serif;color:#1f2429;background:#dfe2e8;padding:36px 44px 52px;width:1200px}
.w{background:#fff;border-radius:12px;box-shadow:0 12px 34px #0003;overflow:hidden}.b{height:40px;background:#f1f3f5;display:flex;align-items:center;justify-content:center;position:relative;font-weight:600;font-size:14px}
.b i{position:absolute;width:12px;height:12px;border-radius:9px;top:14px}.c{padding:30px 40px 34px}h1{font-size:25px;letter-spacing:-.3px}.s{color:#69727c;margin:7px 0 26px}
.r{display:flex}.bar{border-radius:0 4px 4px 0;height:26px}.g{color:#69727c}b.v{font-weight:700}`;
const O = "#E8860C", G = "#aeb6bf";
const win = (bar, h, s, body) => `<style>${css}</style><div class=w><div class=b><i style="left:16px;background:#ed6a5e"></i><i style="left:36px;background:#f5bf4f"></i><i style="left:56px;background:#61c554"></i>${bar}</div><div class=c><h1>${h}</h1><div class=s>${s}</div>${body}</div></div>`;
const hb = (v, max, color, label, w) => `<div class=r style="align-items:center;gap:10px"><div class=bar style="width:${(v / max) * w}px;background:${color}"></div><b class=v>${label}</b></div>`;

const tiles = win("숫자로 보기", "5일 동안 만든 것", "2027년 1월 2일 저장소 기준. 커밋은 합치기 커밋을 뺀 수",
  `<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px">${D.tiles.map(([n, t]) => `<div style="border:1px solid #e3e7eb;border-radius:10px;padding:22px 20px"><div style="font-size:38px;font-weight:750;letter-spacing:-1px">${n}</div><div class=g style="margin-top:6px">${t}</div></div>`).join("")}</div>`);

const H = 250, M = 45;
const commits = win("날짜별 커밋", "홈페이지가 먼저, 게임 콘텐츠는 오픈 전 이틀에 몰렸다", "하루에 올린 커밋 수 (합치기 커밋 제외)",
  `<div class=r style="gap:22px;margin-bottom:14px"><span><i style="display:inline-block;width:12px;height:12px;border-radius:3px;background:${O};margin-right:7px"></i>서버 저장소 (맵, 데이터팩, 리소스팩)</span><span><i style="display:inline-block;width:12px;height:12px;border-radius:3px;background:${G};margin-right:7px"></i>홈페이지 저장소 (홈페이지, 설치기)</span></div>
  <div class=r style="height:${H + 30}px;align-items:flex-end;border-bottom:1px solid #cfd5db">${D.commits.map(([d, a, b]) => `<div style="flex:1;display:flex;flex-direction:column;align-items:center"><b style="font-size:18px;margin-bottom:6px">${a + b}</b>${b ? `<div style="width:84px;height:${(b / M) * H}px;background:${G};border-radius:4px 4px 0 0;color:#1f2429;text-align:center;line-height:${(b / M) * H}px;font-size:13px">${b > 4 ? b : ""}</div>` : ""}${a ? `<div style="width:84px;margin-top:2px;height:${(a / M) * H}px;background:${O};text-align:center;line-height:${(a / M) * H}px;font-size:13px">${a > 4 ? a : ""}</div>` : ""}</div>`).join("")}</div>
  <div class=r style="margin-top:9px">${D.commits.map(([d]) => `<div class=g style="flex:1;text-align:center">${d}</div>`).join("")}</div>`);

const speed = win("서버 성능", "틱은 절반 이하로, 가장 긴 멈춤은 8.6초에서 0.4초로", "세 값은 서로 다른 시험의 결과라 막대 길이는 각 칸 안에서만 비교",
  `<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:34px">${D.speed.map((p) => `<div><b style="font-size:17px">${p.t}</b><div class=g style="margin:4px 0 18px;font-size:13.5px">${p.n}</div>${p.b.map(([t, v], i) => `<div style="margin-bottom:14px"><div style="margin-bottom:5px">${t}</div>${hb(v, Math.max(...p.b.map((x) => x[1])), i ? O : G, v + p.u, 215)}</div>`).join("")}</div>`).join("")}</div>`);

const price = win("밸런스 조정", "토큰 값을 40엽전에서 12엽전으로 내렸다", "한 달 동안 즐기는 서버에 맞춘 값. 회색은 바꾸기 전, 주황색은 지금. 일주일에 살 수 있는 토큰은 4개에서 28개로 늘렸다",
  `<div style="display:grid;grid-template-columns:1.15fr 1fr;gap:56px"><div><b style="font-size:17px">값과 보상</b><div style="height:14px"></div>${D.price.map(([t, a, b, u]) => `<div class=r style="align-items:center;margin-bottom:13px"><div style="width:142px">${t}</div><div>${[[a, G], [b, O]].map(([v, c]) => `<div class=r style="align-items:center;gap:9px;margin:2px 0"><div style="width:${(v / 120) * 250}px;height:15px;background:${c};border-radius:0 4px 4px 0"></div><b class=v style="font-size:13.5px">${v}${u}</b></div>`).join("")}</div></div>`).join("")}</div>
  <div><b style="font-size:17px">한복 뽑기 확률</b><div class=g style="margin:4px 0 16px;font-size:13.5px">10번째에는 영웅 이상 보장</div>${D.odds.map(([t, v]) => `<div class=r style="align-items:center;margin-bottom:15px"><div style="width:52px">${t}</div>${hb(v, 60, O, v + "%", 280)}</div>`).join("")}</div></div>`);

(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 400 }, deviceScaleFactor: 1.5 });
  for (const [n, h] of Object.entries({ "13_numbers": tiles, "14_commits": commits, "15_speed": speed, "16_balance": price })) {
    await p.setContent(h); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: `${out}/${n}.png`, fullPage: true });
  }
  await b.close();
})();

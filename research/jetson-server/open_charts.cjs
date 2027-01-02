// [마크 게임 서버] 기획부터 오픈까지 글과 노션 카드의 그래프.
// 사용: node open_charts.cjs <블로그 그림 폴더> <노션 그림 폴더> [한글 글꼴 woff2]   (자료: data/, playwright 필요)
// 글 폭(약 700px)과 휴대폰(약 340px)에서 읽히도록 폭 720px, 글씨 22px 이상으로 그린다.
const fs = require("fs"), path = require("path"), { chromium } = require("playwright");
const read = (n) => fs.readFileSync(path.join(__dirname, "data", n), "utf8");
const csv = (n) => { const [h, ...r] = read(n).split(/\r?\n/).filter((l) => l && l[0] !== "#").map((l) => l.split(",")); return r.map((x) => Object.fromEntries(h.map((k, i) => [k, x[i]]))); };
const D = JSON.parse(read("open_numbers.json"));
const [blog, notion, font] = process.argv.slice(2);
const ff = font ? `@font-face{font-family:K;font-weight:100 900;src:url(data:font/woff2;base64,${fs.readFileSync(font).toString("base64")})}` : "";
const O = "#E8860C", G = "#aeb6bf", INK = "#1f2429", SUB = "#5b646d";
const css = `${ff}*{box-sizing:border-box;margin:0}body{font:500 24px/1.35 K,"Noto Sans CJK KR",sans-serif;color:${INK};background:#fff;width:720px;padding:26px 24px 28px}
h1{font-size:33px;line-height:1.25;letter-spacing:-.6px;font-weight:800;word-break:keep-all}.s{color:${SUB};font-size:22px;margin:8px 0 24px;word-break:keep-all}.r{display:flex;align-items:center}.v{font-weight:800}
h2{font-size:27px;font-weight:800;margin:0}.n{color:${SUB};font-size:22px}.sec{border-top:2px solid #e3e7eb;padding-top:20px;margin-top:20px}.box{border:2px solid #d5dae0;border-radius:12px;padding:14px 18px}.on{border-color:${O};background:#fff8ee}`;
const page = (h, s, b) => `<style>${css}</style><h1>${h}</h1>${s ? `<div class=s>${s}</div>` : "<div style='height:20px'></div>"}${b}`;
// 이름 | 막대 | 값
const bar = (t, v, max, color, label, { lw = 200, bw = 330, h = 36, mb = 12 } = {}) => `<div class=r style="margin-bottom:${mb}px"><div style="width:${lw}px;flex:none">${t}</div><div style="width:${Math.max(5, (v / max) * bw)}px;height:${h}px;background:${color};border-radius:0 5px 5px 0;flex:none"></div><div class=v style="margin-left:12px;font-size:30px;white-space:nowrap">${label}</div></div>`;

const numbers = page("5일 동안 만든 것", "2027년 1월 2일 저장소 기준, 합치기 커밋 제외",
  `<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">${D.tiles.map(([n, t]) => `<div class=box style="padding:14px 20px 16px"><div style="font-size:58px;line-height:1.15;font-weight:800;letter-spacing:-1.5px">${n}</div><div style="color:${SUB};font-size:25px;white-space:nowrap">${t}</div></div>`).join("")}</div>`);

const H = 330, M = 45, key = (c, t) => `<div class=r><i style="width:22px;height:22px;border-radius:5px;background:${c};margin-right:10px"></i>${t}</div>`;
const seg = (v, c) => (v ? `<div style="width:104px;margin-top:3px;height:${(v / M) * H}px;background:${c};display:flex;align-items:center;justify-content:center;font-weight:700">${v > 4 ? v : ""}</div>` : "");
const commits = page("홈페이지가 먼저, 게임 콘텐츠는 오픈 전 이틀에 몰렸다", "하루에 올린 커밋 수 (합치기 커밋 제외)",
  `${key(O, "서버 저장소 (맵, 데이터팩, 리소스팩)")}${key(G, "홈페이지 저장소 (홈페이지, 설치기)")}
  <div style="display:flex;height:${H + 50}px;align-items:flex-end;border-bottom:2px solid #cfd5db;margin-top:10px">${D.commits.map(([, a, b]) => `<div style="flex:1;display:flex;flex-direction:column;align-items:center"><b style="font-size:32px;font-weight:800">${a + b}</b>${seg(b, G)}${seg(a, O)}</div>`).join("")}</div>
  <div style="display:flex;margin-top:8px">${D.commits.map(([d]) => `<div style="flex:1;text-align:center">${d}</div>`).join("")}</div>`);

const speed = page("틱은 절반 이하로, 가장 긴 멈춤은 8.6초에서 0.4초로", "막대 길이는 각 칸 안에서만 비교",
  D.speed.map((p, i) => `<div ${i ? "class=sec" : ""}><h2>${p.t}</h2><div class=n style="margin:2px 0 12px">${p.n}</div>${p.b.map(([t, v], j) => bar(t, v, Math.max(...p.b.map((x) => x[1])), j ? O : G, v + p.u, { mb: 8 })).join("")}</div>`).join(""));

const balance = page("토큰 값을 40엽전에서 12엽전으로 내렸다", "일주일에 살 수 있는 토큰은 4개에서 28개로 늘렸다",
  `<div style="display:flex;gap:28px;margin-bottom:16px">${key(G, "바꾸기 전")}${key(O, "지금")}</div>${D.price.map(([t, a, b, u]) => `<div class=r style="margin-bottom:16px"><div style="width:180px">${t}</div><div>${[[a, G], [b, O]].map(([v, c]) => `<div class=r style="height:34px"><div style="width:${(v / 120) * 330}px;height:26px;background:${c};border-radius:0 5px 5px 0;margin-right:12px"></div><span class=v style="font-size:26px">${v}${u}</span></div>`).join("")}</div></div>`).join("")}
  <div class=sec><h2>한복 뽑기 확률</h2><div class=n style="margin:2px 0 12px">10번째에는 영웅 이상 보장</div>${D.odds.map(([t, v]) => bar(t, v, 60, O, v + "%", { lw: 90, bw: 440, h: 32, mb: 8 })).join("")}</div>`);

const ST = { 완료: "#d5ecd5", "저장소에 반영": "#cfe3ef", 예정: "#fde7b5", 아이디어: "#e8e8e8" };
const plan = page("기획 노션", `우리 모토: 딸깍! 우리 서버에 들어와서 마인크래프트를 즐기자`,
  D.plan.map(([k, ...t], i) => `<div style="margin-top:${i ? 18 : 0}px"><span class=v style="background:${ST[k]};border-radius:8px;padding:4px 14px">${k}</span><div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px">${t.map((x) => `<div class=box style="padding:12px 16px;font-weight:700">${x}</div>`).join("")}</div></div>`).join("") + `<div class=n style="margin-top:20px;word-break:keep-all">기획 노션의 글을 옮겨 다시 그린 그림. 이름과 공개하지 않은 카드는 뺐다 (2027년 1월 2일)</div>`);

// 아래는 노션 카드용
const r1 = (v) => (Math.round(v * 10 + 1e-9) / 10).toFixed(1); // 6.15를 6.2로
const avg = (a) => a.reduce((x, y) => x + y, 0) / a.length;
const B = read("server_bench.txt").split(/\r?\n/).filter((l) => l && l[0] !== "#").map((l) => { const [n, v] = l.split("\t"); return [n, avg(v.split(" ").map(Number))]; });
const SHORT = ["공식 서버", "Fabric + 최적화", "Paper (베타)"];
const bench = page("Fabric의 틱 처리 시간은 공식 서버의 절반 이하", "1틱 처리 시간, 3회 평균. 몹 300마리, 접속자 없음", B.map(([, v], i) => bar(SHORT[i], v, 13.2, i === 1 ? O : G, r1(v) + "ms", { h: 52, mb: 16 })).join(""));

const P = csv("pregen.txt");
const pregen = page("땅을 미리 만들자 가장 긴 멈춤이 8.6초에서 0.4초로", "봇 8명을 1,000칸 밖으로 보냄, 두 번씩 측정",
  P.map((x, i) => bar(`${x.map === "plain" ? "원래 땅" : "미리 만든 땅"} ${x.run}차`, x.longest_stall_ms / 1000, 8.7, x.map === "plain" ? G : O, (x.longest_stall_ms / 1000).toFixed(1) + "초", { h: 46, mb: i === 1 ? 28 : 10 })).join(""));

const W = csv("profile.txt").filter((x) => x.test === "run" && x.map === "old" && x.part === "all"), wa = (k) => avg(W.map((x) => +x[k]));
const where = page(`서버가 일한 시간의 약 ${Math.round(wa("mob_tick") + wa("mob_spawn"))}%는 몹 계산이다`, "봇 12명이 흩어져 활동, 두 번 평균",
  [["몹 움직임과 판단", "mob_tick"], ["몹이 생길 자리 찾기", "mob_spawn"], ["청크 불러오기", "chunk_load"], ["플레이어 요청 처리", "packets"], ["식물, 물, 기계", "block_tick"], ["그 밖", "other"]].map(([t, k], i) => bar(t, wa(k), 45, i < 2 ? O : G, Math.round(wa(k)) + "%", { lw: 232, bw: 330, h: 40 })).join(""));

const tx = (x, y, t, o = {}) => `<text x="${x}" y="${y}" font-size="${o.s || 23}" font-weight="${o.w || 500}" fill="${o.c || INK}" text-anchor="${o.a || "start"}">${t}</text>`;
const svg = (h, b) => `<svg width=672 height=${h} style="display:block;overflow:visible" font-family="K,Noto Sans CJK KR">${b}</svg>`;
const L = csv("loadtest.txt");
const load = page("멀리 보낸 직후에만 20에서 8 TPS로 떨어졌다", "봇 19명, 5초마다 측정. 20 TPS가 정상",
  [["spread", "흩어져 활동", "10분"], ["gathered", "한곳에 모임", "5분"], ["far", "멀리 보내기", "3분"]].map(([k, t, m], i) => {
    const v = L.filter((x) => x.test === k).map((x) => [+x.elapsed_s, +x.tps]), e = Math.max(...v.map((p) => p[0])), c = k === "far" ? O : "#7d868f", X = (s) => 50 + (s / e) * 610, Y = (q) => 148 - (q / 20) * 130, lo = v.reduce((a, b) => (b[1] < a[1] ? b : a));
    return `<div ${i ? "class=sec" : ""}><div class=r style="justify-content:space-between;margin-bottom:10px"><h2>${t} <span class=n style="font-weight:500">${m}</span></h2><span class=v style="font-size:28px">최저 ${lo[1].toFixed(1)} TPS</span></div>${svg(160, [0, 10, 20].map((q) => `<line x1=50 x2=660 y1=${Y(q)} y2=${Y(q)} stroke="${q ? "#e8ebee" : "#cfd5db"}" stroke-width=2 />` + tx(38, Y(q) + 8, q, { a: "end", s: 22, c: SUB })).join("") + `<polyline points="${v.map((p) => X(p[0]) + "," + Y(p[1])).join(" ")}" fill=none stroke="${c}" stroke-width=3.5 stroke-linejoin=round /><circle cx=${X(lo[0])} cy=${Y(lo[1])} r=8 fill="${c}" stroke=#fff stroke-width=3 />`)}</div>`;
  }).join(""));

const R = csv("loadtest_stages.txt").filter((x) => x.test === "ramp"), fit = (y) => { const n = R.map((x) => +x.bots), mx = avg(n), my = avg(y), s = n.reduce((a, q, i) => a + (q - mx) * (y[i] - my), 0) / n.reduce((a, q) => a + (q - mx) ** 2, 0); return [s, my - s * mx]; };
const scaling = (() => {
  const X = (n) => 50 + ((n - 3) / 29) * 600, Y = (v) => 410 - (v / 68) * 400; let b = [0, 20, 40, 60].map((q) => `<line x1=50 x2=660 y1=${Y(q)} y2=${Y(q)} stroke="${q ? "#e8ebee" : "#cfd5db"}" stroke-width=2 />` + tx(40, Y(q) + 8, q, { a: "end", s: 22, c: SUB })).join("") + `<line x1=50 x2=660 y1=${Y(50)} y2=${Y(50)} stroke="${INK}" stroke-width=2.5 stroke-dasharray="9 7"/>` + tx(56, Y(50) - 12, "한계 50ms", { w: 700 });
  for (const [k, c, up] of [["tick_mean_ms", "#7d868f", 0], ["tick_p95_ms", O, 1]]) {
    const y = R.map((x) => +x[k]), [s, i] = fit(y), e = (50 - i) / s;
    b += `<polyline points="${R.map((x, j) => X(+x.bots) + "," + Y(y[j])).join(" ")}" fill=none stroke="${c}" stroke-width=4 /><line x1=${X(19)} y1=${Y(s * 19 + i)} x2=${X(32)} y2=${Y(s * 32 + i)} stroke="${c}" stroke-width=3.5 stroke-dasharray="4 7"/>` + R.map((x, j) => `<circle cx=${X(+x.bots)} cy=${Y(y[j])} r=9 fill="${c}" stroke=#fff stroke-width=3 />` + tx(X(+x.bots), Y(y[j]) + (up && j < 2 ? -18 : 36), Math.round(y[j]), { a: "middle", w: 700 })).join("") + `<circle cx=${X(e)} cy=${Y(50)} r=10 fill="${c}" stroke=#fff stroke-width=3 />` + tx(X(e) + (up ? -4 : 0), Y(50) + (up ? -22 : 42), `${Math.floor(e)}명`, { a: "middle", w: 800, s: 32 });
  }
  b += [5, 10, 15, 20, 25, 30].map((n) => tx(X(n), 442, n, { a: "middle", s: 22, c: SUB })).join("");
  return page("모두 흩어지면 21명 근처가 끝", "흩어져 활동하는 인원(명)과 틱 시간(ms)", `<div style="display:flex;gap:28px;margin-bottom:14px">${key("#7d868f", "평균")}${key(O, "느린 5%")}</div>${svg(452, b)}<div class=n style="margin-top:12px;word-break:keep-all">점선은 세 점으로 그은 직선이고, 직접 잰 값이 아니다</div>`);
})();

const layers = page("한 겹이 뚫려도 다음 겹에서 멈춘다", "주소를 알아도 여섯 겹을 지나야 한다",
  [["공유기", "게임과 음성 포트만 전달"], ["방화벽 규칙", "연결이 몰리면 1시간 차단", 1], ["로그 감시", "로그인이 여러 번 거절되면 1시간 차단", 1], ["정품 확인", "Mojang 서버로 계정을 확인"], ["화이트리스트", "등록한 사람만 입장"], ["서버 권한", "전용 계정으로 실행, 관리자 권한 없음"]].map(([t, d, on], i) => `<div class="box r ${on ? "on" : ""}" style="margin-bottom:10px;padding:16px 18px"><div class=v style="width:44px;font-size:30px;color:${on ? "#b56200" : SUB}">${i + 1}</div><div class=v style="width:170px;font-size:26px">${t}</div><div style="flex:1;word-break:keep-all">${d}</div></div>`).join(""));

const row = (a, m, b, on) => `<div class=r style="margin-bottom:14px"><div class="box ${on & 1 ? "on" : ""}" style="width:258px;text-align:center">${a}</div><div style="flex:1;text-align:center;font-size:22px;color:${SUB};line-height:1.2">${m}<div style="font-size:34px;line-height:1;color:${INK}">→</div></div><div class="box ${on & 2 ? "on" : ""}" style="width:258px;text-align:center">${b}</div></div>`;
const bx = (t, d) => `<b style="font-size:26px;font-weight:800">${t}</b><div class=n>${d}</div>`, SV = bx("Fabric 서버", "Jetson Orin NX");
const structure = page("Jetson 한 대에 연결된 것", "",
  row(bx("플레이어", "자바판 26.4.1"), "게임, 음성", SV, 2) + row(bx("관리 창", "상태, 명령, 로그"), "명령", SV, 3) + row(SV, "매일 05:00", bx("비공개 저장소", "월드 백업"), 1) +
  `<div class=sec></div>` + row(bx("팀 저장소", "건물, 데이터팩"), "검사 통과", bx("자동 반영", "2분마다 확인"), 2) + row(bx("자동 반영", "실패하면 되돌림"), "/reload", SV, 3) + row(bx("자동 반영", "성공과 실패"), "결과", bx("디스코드", "알림"), 1));

const deploy = `<style>${css}body{background:#1d2127;color:#e6e9ec;padding:26px}p{margin-bottom:10px;word-break:keep-all}time{color:#8fa1b3;margin-right:14px}</style><h1 style="font-size:30px;margin-bottom:18px">첫 자동 반영: 16초</h1>${read("deploy_log.txt").split(/\r?\n/).filter((l) => /^\d/.test(l)).map((l) => `<p><time>${l.slice(0, 8)}</time>${l.slice(8).trim()}</p>`).join("")}`;

const flow = page("플레이어가 처음 들어와서 하는 일", "", D.flow.map(([t, d], i) => `<div class="box r ${i === 1 || i === 4 ? "on" : ""}" style="padding:14px 18px"><div class=v style="width:50px;font-size:32px;color:#b56200">${i + 1}</div><div class=v style="width:165px;font-size:27px">${t}</div><div style="flex:1;word-break:keep-all">${d}</div></div>${i < D.flow.length - 1 ? `<div style="text-align:center;font-size:26px;line-height:34px;color:${SUB}">↓</div>` : ""}`).join(""));

const inst = page("설치기가 오픈까지 바뀐 과정", "설치기 버전과 그때 더한 것",
  D.installer.map(([v, d, t], i) => `<div class="box r ${i === D.installer.length - 1 ? "on" : ""}" style="margin-bottom:10px"><div class=v style="width:92px;font-size:32px">${v}</div><div class=n style="width:92px">${d}</div><div style="flex:1;word-break:keep-all">${t}</div></div>`).join(""));

const tl = (t, c, a, w, o) => `<div class=r style="height:58px"><div style="width:120px">${t}</div><div style="position:relative;flex:1;height:44px;background:#f1f3f5;border-radius:6px"><div style="position:absolute;left:${a}px;width:${w}px;height:44px;border-radius:6px;background:${c};color:${INK};display:flex;align-items:center;justify-content:center;font-weight:700;white-space:nowrap">${o}</div></div></div>`;
const titles = page("채팅이 안내 글씨를 가리지 않게", "글씨가 사라지고 약 0.3초 뒤에 채팅이 나온다. 길이는 설명을 위해 단순하게 그렸다",
  `<h2 style="margin-bottom:6px">고치기 전</h2>${tl("큰 글씨", G, 0, 250, "안내 글씨")}${tl("채팅", "#f0b9a8", 20, 520, "글씨 위에 겹침")}<div class=sec><h2 style="margin-bottom:6px">고친 뒤</h2>${tl("큰 글씨", G, 0, 250, "안내 글씨")}${tl("채팅", O, 264, 288, "이어서 나옴")}</div>`);

// Claude 프로젝트 협업 카드. 스레드 수는 2027-01-03 01:33 프로젝트 스레드 목록(26개)과 각 스레드의 실행 장치 기록, 시각은 설치기 전달 스레드의 메시지 시각
const c3 = (t, d, on) => `<div class="box ${on ? "on" : ""}" style="flex:1;padding:14px 8px 16px;text-align:center"><b style="font-size:27px;font-weight:800">${t}</b>${d.map((x) => `<div class=n style="white-space:nowrap">${x}</div>`).join("")}</div>`;
const dn = (t) => `<div class=r style="justify-content:center;height:58px;font-size:22px;color:${SUB}"><span style="font-size:34px;color:${INK};margin-right:12px">↓</span>${t}</div>`;
const orch_structure = page("말은 한곳에 하고, 일은 세 곳에서 한다", "", `<div class=r>${c3("나", ["요청, 결정, 승인"])}</div>${dn("프로젝트 채팅 하나")}<div class=r>${c3("총괄 Claude", ["일을 스레드로 나누고 결과를 모음"], 1)}</div>${dn("스레드")}
  <div style="display:flex;gap:12px">${c3("젯슨 Claude", ["서버컴", "모드 개발", "시험 서버", "로그 조사"], 1)}${c3("데스크탑 Claude", ["개발컴", "게임 폴더", "파일 확인", "Chrome 화면"], 1)}${c3("클라우드 Claude", ["내 기기 밖", "홈페이지", "노션, 블로그", "조사"], 1)}</div>${dn("기록과 결과물을 함께 씀")}
  <div style="display:flex;gap:12px">${c3("공유 메모리", ["결정과 상태"])}${c3("프로젝트 파일", ["설치기, 그림"])}${c3("GitHub", ["코드와 PR"])}</div>`);
const orch_threads = page("스레드 26개 가운데 19개가 젯슨에서 일했다", "스레드가 일한 곳, 2026년 12월 31일부터 1월 3일 새벽까지", [["젯슨 (서버컴)", 19], ["데스크탑 연결", 2], ["클라우드만", 5]].map(([t, v], i) => bar(t, v, 19, i < 2 ? O : G, v + "개", { h: 52, mb: 16, bw: 350 })).join(""));
const orch_relay = page("젯슨이 만든 설치기를 데스크탑까지 옮기기", "1월 1일, 9.3MB 설치기",
  [["젯슨", "설치기를 만들어 프로젝트 파일에 올림", "", 1], ["총괄", "파일과 확인값(SHA-256)을 넘김", "21:58:47"], ["데스크탑", "폴더에 넣고 확인값 비교", "21:59:07", 1], ["나", "설치기를 직접 실행", "23:17:59"], ["데스크탑", "새 모드가 맞게 들어갔는지 확인", "23:18:10", 1]].map(([w, d, t, on], i) => `${i ? `<div style="text-align:center;font-size:${i === 2 || i === 4 ? 25 : 26}px;line-height:38px;${i === 2 || i === 4 ? "font-weight:800;color:#b56200" : "color:" + SUB}">↓${i === 2 ? " 20초" : i === 4 ? " 11초" : ""}</div>` : ""}<div class="box r ${on ? "on" : ""}" style="padding:13px 18px"><div class=v style="width:120px;font-size:25px">${w}</div><div style="flex:1;word-break:keep-all">${d}</div><div class=n style="margin-left:10px">${t}</div></div>`).join(""));

// 본인이 연 PR 40개를 기록에 남은 표시로 나눔. 젯슨: 본문의 스레드가 젯슨에서 돈 것(데이터팩 저장소 12, 홈페이지 2).
// 클라우드: 본문의 세션 주소나 클라우드 스레드(데이터팩 저장소 2, 홈페이지 5). 나머지 19개는 컴퓨터를 알려 주는 표시가 없음.
const orch_prs = page("PR 40개 가운데 21개는 만든 곳이 남았다", "내가 Claude와 연 PR, 저장소 두 곳, 12월 31일부터 1월 3일까지", [["젯슨 스레드", 14, O], ["클라우드", 7, O], ["컴퓨터 표시 없음", 19, G]].map(([t, v, c]) => bar(t, v, 19, c, v + "개", { h: 52, mb: 16, bw: 350 })).join(""));

// 카드 표지: 작은 카드에서도 읽히게 숫자 하나만 크게
const cover = (t, a, b) => `<style>${css}body{height:450px;padding:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:#fff8ee}</style><div style="font-size:46px;font-weight:700">${t}</div><div style="font-size:${b ? 84 : 128}px;line-height:1.3;font-weight:800;letter-spacing:-3px;white-space:nowrap">${b ? `<span style="color:#8a939c">${a}</span> → ` : ""}<span style="color:#c46a00">${b || a}</span></div>`;

(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 720, height: 400 }, deviceScaleFactor: 2 });
  const sets = [[blog, { "02_plan_notion": plan, "13_numbers": numbers, "14_commits": commits, "15_speed": speed, "16_balance": balance }],
    [notion, { bench, structure, layers, deploy, load, where, scaling, pregen, flow, cover_plan: cover("기획부터 오픈까지", "5일"), cover_jetson: cover("1틱 처리 시간", "13.1", "6.2ms"), cover_balance: cover("뽑기 토큰", "40", "12엽전"), cover_deploy: cover("첫 자동 반영", "16초"), cover_load: cover("봇 19명", "20 TPS"), cover_pregen: cover("가장 긴 멈춤", "8.6", "0.4초"), installer: inst, titles, cover_pots: cover("마을 장식 항아리", "72개"), cover_titles: cover("글씨 뒤에 채팅", "0.3초"), cover_gacha: cover("뽑기 전에", "자리 확인"), cover_sky: cover("세계의 바닥", "-64칸"), cover_warning: cover("설치기 보안 경고", "2번 차단"), orch_structure, orch_threads, orch_relay, orch_prs, cover_orch: cover("젯슨과 데스크탑을 한 채팅으로", "26 스레드") }]];
  for (const [dir, s] of sets) for (const [n, h] of Object.entries(s)) {
    await p.setViewportSize({ width: 720, height: n.startsWith("cover") ? 450 : 200 });
    await p.setContent(h); await p.evaluate(() => document.fonts.ready);
    const over = await p.evaluate(() => document.documentElement.scrollWidth); if (over > 720) console.log("넘침", n, over);
    await p.screenshot({ path: `${dir}/${n}.png`, fullPage: true });
  }
  await b.close();
})();

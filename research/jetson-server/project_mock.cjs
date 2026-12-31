// [마크 게임 서버] Claude 프로젝트 연결 글의 화면 그림. 사용: node project_mock.cjs <출력 폴더>  (playwright, Noto Sans CJK KR 필요)
// 31, 32는 실제 캡처가 아니라 예시로 다시 그린 화면이다. 요청 문장, 이름, 명령은 모두 바꾼 값이다.
// 33은 공개된 홈페이지를 그대로 찍은 화면이다.
const { chromium } = require("playwright");
const OUT = process.argv[2];
const css = `*{box-sizing:border-box;margin:0}body{font:17px/1.6 "Noto Sans CJK KR";color:#22262b;background:#dfe3e8;padding:36px 40px 0;width:1280px}
.win{background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 10px 32px #5a636e66}.bar{height:40px;background:#f3f4f6;display:flex;align-items:center;justify-content:center;position:relative;font-size:16px}
.bar i{position:absolute;left:16px;width:12px;height:12px;border-radius:50%;background:#ed6a5e;box-shadow:22px 0 #f5bf4f,44px 0 #62c554}
.main{display:flex}.side{width:350px;background:#fafbfc;border-right:1px solid #dfe3e8;padding:22px 18px}.side h3,.chat h3{font-size:15px;color:#6d747d;font-weight:400;margin-bottom:12px}
.t{border:1px solid #dfe3e8;border-radius:10px;background:#fff;padding:10px 14px;margin-bottom:10px}.t.on{border:2px solid #e8830c;background:#fff8ef}.t b{display:block;font-size:16px}.t span{font-size:14px;color:#6d747d}
.chat{flex:1;padding:22px 30px 26px}.u{margin:0 0 18px auto;width:fit-content;max-width:74%;background:#eceff2;border-radius:14px;padding:12px 18px}.a{margin-bottom:18px;max-width:88%}.a small,.sm{color:#6d747d;font-size:15px}
.th{display:inline-block;border:1px solid #c3c9d0;border-radius:9px;padding:6px 14px;margin:8px 8px 0 0;font-size:15px}
.ask{border:2px solid #e8830c;background:#fff8ef;border-radius:12px;padding:16px 20px;margin-bottom:18px}code{display:block;font:16px "NanumGothicCoding","Noto Sans Mono CJK KR",monospace;background:#14191d;color:#d7dee4;border-radius:8px;padding:10px 14px;margin:10px 0}
.b{display:inline-block;border:1px solid #c3c9d0;background:#fff;border-radius:8px;padding:5px 20px;margin-right:8px;font-size:15px}.b.p{background:#22262b;color:#fff}
.col{flex:1;padding:22px 28px 26px}.col+.col{border-left:1px solid #dfe3e8}.col h2{font-size:20px;margin-bottom:14px}.ok{border:1px solid #dfe3e8;background:#fafbfc;border-radius:12px;padding:12px 18px;margin-bottom:14px}
.note{text-align:center;color:#6d747d;font-size:16px;padding:18px 0 20px}`;
const page = (title, body) => `<meta charset="utf-8"><style>${css}</style><div class="win"><div class="bar"><i></i>${title}</div><div class="main">${body}</div></div><div class="note">실제 캡처가 아니라 예시로 재구성한 화면입니다. 요청 문장과 이름은 바꾼 내용입니다.</div>`;
const threads = [["닉네임 등록 안내 넣기", "Jetson · 작업 중", 1], ["홈페이지에 안내 올리기", "클라우드 · 작업 중", 1], ["확인 창 줄이기", "Jetson · 끝남"], ["반복되는 로그 조사", "Jetson · 끝남"]];
const chat = page("프로젝트 채팅", `<div class="side"><h3>스레드</h3>${threads.map(([a, b, on]) => `<div class="t ${on ? "on" : ""}"><b>${a}</b><span>${b}</span></div>`).join("")}</div>
<div class="chat"><div class="u">친구들이 닉네임 등록하는 법을 모를 것 같아. 홈페이지랑 디스코드에 안내를 넣어 줘.</div>
<div class="a">두 곳에 나눠 맡기겠습니다. 봇의 실제 동작은 Jetson에서 확인하고, 홈페이지는 클라우드에서 고칩니다.<br><span class="th">스레드 · 닉네임 등록 안내 넣기</span><span class="th">스레드 · 홈페이지에 안내 올리기</span></div>
<div class="u">같은 로그가 계속 나오는데 문제가 있는 건지 봐 줘.</div>
<div class="a">서버는 바꾸지 않고 원인만 조사하겠습니다.<br><span class="th">스레드 · 반복되는 로그 조사</span></div></div>`);
const perm = page("스레드의 확인 창", `<div class="col"><h2>처음: 실행할 때마다 물음</h2>
<div class="ask"><b>이 명령을 실행할까요?</b><code>systemctl status example-server</code><span class="b p">허용</span><span class="b">거부</span></div>
<div class="ask" style="margin-bottom:0"><b>이 명령을 실행할까요?</b><code>python3 make_guide.py</code><span class="b p">허용</span><span class="b">거부</span></div></div>
<div class="col"><h2>지금: 관리자 권한에서만 물음</h2>
<div class="ok"><span class="sm">바로 실행함</span><code style="margin-bottom:2px">systemctl status example-server</code></div><div class="ok"><span class="sm">바로 실행함</span><code style="margin-bottom:2px">python3 make_guide.py</code></div>
<div class="ask" style="margin-bottom:0"><b>이 명령을 실행할까요?</b><code>sudo systemctl restart example-server</code><span class="b p">허용</span><span class="b">거부</span></div></div>`);
(async () => {
  const b = await chromium.launch();
  for (const [n, html] of [["31_project_chat.png", chat], ["32_permission.png", perm]]) {
    const p = await b.newPage({ viewport: { width: 1280, height: 400 }, deviceScaleFactor: 1.5 });
    await p.setContent(html); await p.screenshot({ path: `${OUT}/${n}`, fullPage: true });
  }
  const p = await b.newPage({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 1.5 });
  await p.goto("https://vacation-minecraft.github.io/#chest", { waitUntil: "load" }); await p.waitForTimeout(6000);
  await p.getByText("상자 열기").first().click(); await p.waitForTimeout(4000);
  const el = p.getByText("닉네임 등록하는 방법").first(); await el.scrollIntoViewIfNeeded().catch(() => {});
  await el.evaluate((e) => { e.style.scrollMarginTop = "28px"; e.scrollIntoView({ block: "start" }); }).catch(() => {}); await p.waitForTimeout(1500);
  await p.screenshot({ path: `${OUT}/33_register_guide.png` }); await b.close();
})();

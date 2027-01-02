---
title: "마크 게임 서버"
summary: "Jetson Orin NX 한 대에서 C++ 게임 서버를 만들고 마인크래프트 서버를 운영하며, 지연을 재고 줄이는 개인 프로젝트"
start: "2026-12"
period: "2026.12 ~"
status: 진행 중
team: "개인"
role: "기획, 요구사항 정리, 서버 운영, AI 도구(Claude Code)를 사용한 구현과 측정"
stack: ["C++17", "Boost.Asio", "Python", "Linux", "Jetson Orin NX"]
cover: /images/devlog/jetson-server/2026-12-29/01_architecture.png
links:
  - { label: "GitHub", url: "https://github.com/Cha-nu/asio-dedicated-server" }
order: 82                  # 확인 필요: 목록에서의 위치
draft: false
---

## 어떤 프로젝트인가

NVIDIA Jetson Orin NX 16GB 한 대를 게임 서버로 쓰는 개인 프로젝트입니다. C++과 Boost.Asio로 게임 서버를 직접 만들어 구조를 익히고, 같은 장비에서 친구와 할 마인크래프트 서버를 운영합니다.

두 가지를 함께 하면서 지연이 어디에서 생기는지 재고, 만든 것이 실제로 도움이 되는지 비교합니다.

---

## 시스템 구조

![접속 구조도. 친구 PC는 playit.gg 중계 서버를 거쳐, 집 안의 PC는 UDP 터널을 거쳐 Jetson의 마인크래프트 서버에 접속한다](/images/devlog/jetson-server/2026-12-29/01_architecture.png)

*주황색 테두리가 새로 만든 부분입니다. UDP 터널은 봇으로만 시험했습니다.*

---

## 내가 맡은 것

- 요구사항: 무엇을 만들고 어떤 지연을 줄일지 정했습니다.
- 운영: 서버를 열고 친구와 플레이하며 문제를 찾았습니다.
- 구현: C++ 서버, UDP 터널, 접속 감시기는 Claude Code와 함께 만들었습니다.

---

## 기술적으로 어려웠던 점

- [지연 측정과 서버 점검](/posts/jetson-server-2026-12-29-server-tuning/): Wi-Fi, 패킷 손실, CPU로 나눠 지연을 재고, 공개 전에 월드 버전과 백업 문제를 정리했습니다.
- [Fabric 전환과 백업](/posts/jetson-server-2026-12-31-fabric-backup/): 세 가지 서버를 같은 조건으로 비교하고, 복원과 재부팅을 시험했습니다.
- [한옥마을 시작 지점](/posts/jetson-server-2026-12-31-hanok-village/): 걸어갈 수 있는 칸을 계산해, 길만 걷는 마을이 되었는지 확인했습니다.
- [GitHub 자동 반영](/posts/jetson-server-2026-12-31-auto-deploy/): 합친 내용을 서버에 넣고, 실패하면 되돌리게 했습니다.
- [서버 관리 창](/posts/jetson-server-2026-12-31-admin-window/): 정해진 동작에만 권한을 주는 방식으로 만들었습니다.
- [포트포워딩과 보안](/posts/jetson-server-2026-12-31-port-security/): 밖으로 여는 길을 여섯 겹으로 나눠 막고, 복사본을 직접 공격해 확인했습니다.
- [20명 부하 테스트](/posts/jetson-server-2026-12-31-load-test/): 봇 19명과 함께 접속해 재고, 서버가 일한 시간의 약 59%가 몹 계산이라는 것을 찾았습니다.
- [렉 줄이는 방법 비교](/posts/jetson-server-2026-12-31-lag-reduction/): 알려진 도구를 검토하고, 쓸 수 있는 방법을 같은 조건으로 비교했습니다.
- [홈페이지 연출](/posts/jetson-server-2026-12-31-homepage/): 눈을 뜨고 양을 따라 상자까지 걷는 초대 페이지를 만들고, 화면을 보며 고쳤습니다.
- [Claude 프로젝트 연결](/posts/jetson-server-2026-12-31-claude-project/): 일을 스레드로 나눠 맡기고, 되돌리기 어려운 명령에서만 확인하게 권한을 정했습니다.
- [검토와 판단](/posts/jetson-server-2026-12-31-decisions/): 결정마다 무엇을 토론했고 근거가 무엇이었는지 모았습니다.
- [기획부터 오픈까지](/posts/jetson-server-2027-01-02-open/): 5일 동안 만든 것을 게임 화면과 수치로 모으고, 오픈 전에 고친 문제를 정리했습니다.
- [젯슨 원격 화면](/posts/jetson-server-2027-01-02-remote-desktop/): 모니터 없이 젯슨의 바탕화면을 PC 창으로 열고 파일을 주고받는 도구의 원리와 속도를 정리했습니다.

---

## 돌아보며

<!-- TODO: 진행 중인 프로젝트라 비워 둡니다. -->

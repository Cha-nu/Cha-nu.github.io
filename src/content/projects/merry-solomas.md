---
title: "메리 솔로마스"
summary: "산타와 루돌프가 크리스마스 거리의 커플과 모텔을 부수고, 소울라이크풍 보스 셋과 싸우는 3D 병맛 액션 게임"
start: "2026-12"
period: "2026.12"
status: 완료               # 확인 필요: 더 고칠 계획이 있으면 진행 중
team: "개인"
role: "기획, 요구사항 정리, AI 도구(Claude Code)를 사용한 구현과 검수"   # 확인 필요
engine: "Godot 4.8"
stack: ["GDScript", "Blender", "Python", "Claude Code"]
cover: /images/devlog/merry-solomas/2026-12-25/01_city.png
links:
  - { label: "itch.io에서 플레이", url: "https://chanus.itch.io/merry-solomas" }
order: 75                  # 확인 필요: 목록에서의 위치
draft: false
---

## 어떤 프로젝트인가

메리 솔로마스는 크리스마스에 산타와 루돌프가 거리의 커플을 갈라놓고 모텔을 부수는 3D 액션 게임입니다. 도시를 부숴 조건을 채우면 보스 구역이 열리고, 검성 트리, 대왕백화점, 단벌 신사와 숙녀를 차례로 상대합니다.

[itch.io](https://chanus.itch.io/merry-solomas)에서 브라우저로 바로 하거나 Windows용 파일을 내려받아 할 수 있습니다. 키보드와 마우스가 필요합니다.

---

## 내가 맡은 것

- 기획과 요구사항: 캐릭터별 액션, 보스마다 다른 대응 방법, 컷신과 대사 방향을 정했습니다.
- 검수: 결과를 보고 난이도, 패턴, 글씨 양, 보스 디자인을 다시 요청해 고쳤습니다.
- 구현: 코드, 모델, 소리, 대사는 Claude Code로 만들었습니다. 모델은 Blender를 스크립트로 돌려 만들었습니다.

---

## 기술적으로 어려웠던 점

보스전의 공격 판정과 웹 버전의 성능은 [개발일지](/posts/merry-solomas-2026-12-25-christmas-action/)에 정리했습니다.

<!-- TODO: 확인 필요. 만들고 나서 느낀 점을 받아서 채웁니다. -->

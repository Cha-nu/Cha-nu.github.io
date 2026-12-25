---
title: "ProjectH"
summary: "같은 규칙을 브라우저 Canvas와 Godot 4 두 버전으로 맞춰 만든 횡스크롤 런앤건 게임"
start: "2026-10"
period: "2026.10 ~"
status: 진행 중
team: "1인 개발"           # 확인 필요
role: "기획, 요구사항 정리, AI 도구(Claude Code, Codex)를 사용한 구현과 검수"   # 확인 필요
engine: "Godot 4.7.1 / HTML5 Canvas"
stack: ["JavaScript", "GDScript", "Canvas 2D", "Node.js"]
order: 60
draft: false
---

## 어떤 프로젝트인가

ProjectH는 횡스크롤 런앤건 게임입니다. 스테이지를 지나며 적을 쓰러뜨리고, 붙잡힌 꿀벌을 구출하고, 스테이지 끝에서 보스와 싸웁니다.

같은 게임 규칙을 두 곳에 구현합니다. 브라우저 버전은 DOM과 분리된 시뮬레이션(`game.js`)과 Canvas 렌더러로 만들고, Godot 4.7.1 버전은 같은 규칙을 GDScript로 옮겼습니다. 두 버전의 동작이 같은지는 양쪽에 같은 이름의 테스트를 두고 확인합니다.

<!-- TODO: 왜 만들었는지, 대표 이미지(cover) 또는 영상(video)을 받아서 채웁니다. -->

---
## 내가 맡은 것

- 게임 규칙과 요구사항: 무엇을 어떻게 바꿀지 정하고, 결과를 플레이해 보며 검수했습니다.
- 구현: 코드는 Claude Code와, 그림 일부는 Codex와 함께 만들었습니다.

<!-- TODO: 확인 필요 -->

---
## 기술적으로 어려웠던 점

- [코요테 타임과 점프 선입력, 아랫점프](/posts/project-h-tech-coyote-time/)

<!-- TODO: 진행 중인 프로젝트라 비워 둡니다. -->

---
title: "[증강 알까기] Steam 출시 체크리스트와 검토 요청"
published: 2026-12-09
description: "본편과 데모의 Steamworks 상점 페이지 체크리스트를 채우고 검토를 요청했습니다. 채우면서 손이 많이 간 항목과 남은 빌드 체크리스트를 기록합니다."
category: 개발일지
project: augmented-alkagi
tags: ["Steam", "Steamworks", "출시"]
image: /images/augmented-alkagi-2026-12-09-steam-review-request/01_main_release_progress.png
draft: false
---

## 요구사항

증강 알까기를 Steam에 내려면 Steamworks의 출시 체크리스트를 채우고 Valve의 검토를 통과해야 합니다. 체크리스트는 상점 페이지(Store Presence)와 빌드(Game Build) 두 가지이고, 본편과 데모는 앱이 따로라서 각각 채웁니다.

- 본편과 데모의 상점 페이지 체크리스트를 채우고 검토를 요청합니다.
- 본편과 데모의 빌드 체크리스트를 채우고 검토를 요청합니다.
- 완료 기준은 네 가지 검토가 모두 승인되는 것입니다.

---
## 한 일

1. 실제 앱 ID로 설정을 바꿨습니다. 테스트용 480(Spacewar) 설정은 별도 프로필에 남겼습니다.
2. 데모 전용 빌드 타깃을 추가했습니다. 데모는 바둑판 맵만 고를 수 있고 데모 앱 ID를 씁니다.
3. 전체 언어를 스테이징하고 SteamPipe 업로드 스크립트(`UploadSteam.ps1`)를 만들었습니다.
4. 본편과 데모의 상점 페이지 체크리스트를 채우고, 12월 8일 새벽에 검토를 요청했습니다.

![본편 출시 진행 화면. 상점 페이지는 검토 대기, 빌드는 체크리스트 미완료로 표시됩니다.](/images/augmented-alkagi-2026-12-09-steam-review-request/01_main_release_progress.png)

본편의 출시 진행 화면입니다. 왼쪽 칸은 상점 페이지가 검토 대기열에 들어갔다는 뜻이고, 가운데 칸은 빌드 체크리스트가 아직 남았다는 뜻입니다. 화면의 요청 날짜가 12월 7일로 보이는 것은 Steamworks가 미국 시간으로 표시하기 때문입니다. 계정 이름과 앱 ID는 가렸습니다.

![데모 출시 진행 화면. 본편과 같은 상태입니다.](/images/augmented-alkagi-2026-12-09-steam-review-request/03_demo_release_progress.png)

데모도 같은 상태입니다. 데모는 출시 조건에 "출시 예정으로 2주 공개" 항목이 없습니다.

---
## 상점 페이지 체크리스트

![상점 페이지 체크리스트. 모든 항목이 끝난 상태입니다.](/images/augmented-alkagi-2026-12-09-steam-review-request/04_store_checklist.png)

상점 페이지 체크리스트의 항목입니다. 기본 정보, 설명, 지원 인원, 콘텐츠 설문, 출시 예정일, 컨트롤러 지원 설명, 스크린샷 5장 이상, 캡슐 이미지, 라이브러리 에셋, 지원 정보, 개발사·배급사 이름, 태그, 앱 아이콘, 바로가기 아이콘을 모두 채워야 검토를 요청할 수 있습니다.

![상점 페이지 편집 화면. 탭마다 체크리스트 항목을 채웁니다.](/images/augmented-alkagi-2026-12-09-steam-review-request/05_store_editor.png)

항목은 상점 페이지 편집 화면의 탭에서 채웁니다. 기본 정보, 설명, 등급, 그래픽 에셋, 트레일러 탭이 체크리스트 항목과 이어져 있습니다.

---
## 손이 많이 간 항목

| 항목 | 내용 |
| --- | --- |
| 캡슐 이미지 | 크기별로 여러 장이 필요합니다. 원본을 만든 뒤 AI에게 규격에 맞춰 달라고 했습니다. |
| 스크린샷 | 게임 화면을 찍은 뒤 AI에게 규격에 맞춰 달라고 했습니다. |
| 연령 등급 설문 | 문항에 답하기만 하면 되어 어렵지 않았습니다. |
| 가격 | 아직 정하지 못했습니다. |

---
## 유의사항

- <strong>게임 설명은 언어마다 따로 씁니다.</strong> 상점 페이지 편집 화면의 언어 목록에 있는 언어별로 게임 설명을 모두 작성해야 했습니다.

![설명 편집기의 언어 선택 상자. 언어를 바꿔 가며 설명을 입력합니다.](/images/augmented-alkagi-2026-12-09-steam-review-request/06_description_language.png)

설명 편집기 위의 언어 선택 상자에서 언어를 고르면 그 언어의 설명 칸이 열립니다. 현지화(Localization) 탭에서 한꺼번에 올리는 방법도 화면에 안내되어 있습니다.

- <strong>검토에는 시간이 걸립니다.</strong> 화면 안내에 따르면 상점 페이지 검토는 보통 영업일 3\~5일, 빌드 검토는 최대 영업일 14일입니다.
- <strong>출시 가능 시점에 조건이 있습니다.</strong> 본편은 상점 페이지가 "출시 예정"으로 2주 이상 공개되어야 하고, 첫 앱 등록비 결제 후 21일이 지나야 합니다.

---
## 결과

상점 페이지 검토는 본편과 데모 모두 대기 중이고, 아직 반려나 수정 요청은 받지 않았습니다.

빌드 검토는 아직 요청하지 못했습니다. 빌드 체크리스트에 남은 항목이 있기 때문입니다.

![본편 빌드 체크리스트. 초록색이 끝난 항목입니다.](/images/augmented-alkagi-2026-12-09-steam-review-request/02_main_build_checklist.png)

본편 빌드 체크리스트에서 남은 항목은 다음과 같습니다.

- 가격 게시 (Published Pricing)
- 게임플레이 트레일러 공개
- 빌드 설정 (At Least One Build Configured)
- Steam으로 5분 이상 플레이
- 실행 옵션 정의 (Launch Options)
- 공통 재배포 패키지 (Common Redistributables)

---
## 참고한 글

- [Steamworks 온보딩 문서](https://partner.steamgames.com/doc/gettingstarted/onboarding?l=koreana)
- [스팀 출시 과정 자료 조사 및 정리 (인디 게임 개발 마이너 갤러리)](https://gall.dcinside.com/mgallery/board/view/?id=game_dev&no=154024)
- [스팀출시 강좌 1편 (인디 게임 개발 마이너 갤러리)](https://gall.dcinside.com/mgallery/board/view/?id=game_dev&no=56289)

---
## 다음 할 일

- [ ] 가격 정하고 게시하기
- [ ] 트레일러 올리기
- [ ] 빌드 체크리스트 남은 항목 채우고 빌드 검토 요청하기
- [ ] 상점 페이지 검토 결과 확인하기

---
title: "딱대 (Justick)"
summary: "가락시장 농산물 6종의 도매가를 매일 수집·예측해 보여주는 Spring Boot 기반 시세 예측 웹 서비스"
start: "2025-03"
period: "2025.03 ~ 2025.06 (약 4개월, 캡스톤 디자인)"
status: 완료
team: "3인 (기여도 약 60%)"
role: "백엔드 API · 데이터 수집/전처리 파이프라인 · 시스템 구성 · 배포 자동화"
engine: "Spring Boot 3.4"
stack: ["Java 21", "Spring Boot", "JPA", "MySQL", "Python", "Docker", "NGINX", "systemd"]
cover: https://github.com/user-attachments/assets/a2982a41-a85c-41a2-8e66-0d35ba954cef
links:
  - { label: "Backend", url: "https://github.com/Cha-nu/Justick_back" }
  - { label: "System", url: "https://github.com/Cha-nu/Justick_system" }
  - { label: "Server", url: "https://github.com/Cha-nu/Justick_server" }
  - { label: "Front", url: "https://github.com/Cha-nu/Justick_front" }
order: 100
draft: false
---

## 어떤 프로젝트인가

국내 최대 농산물 도매시장인 가락시장의 시세를 매일 자동으로 수집하고, 내일·1주·4주 뒤 도매가를 예측해 그래프로 보여주는 웹 서비스입니다. 대상은 배추·양파·감자·무·고구마·토마토 6종이며, 등급(특·상)별로 실제값과 예측값을 함께 제공합니다.

사람이 손대지 않아도 매일 데이터가 쌓이고, 모델이 갱신되고, 코드 변경이 서버에 반영되는 구조를 만드는 것이 목표였습니다. 프로젝트는 끝났고 서버는 내려간 상태입니다.

![딱대 메인 페이지](https://github.com/user-attachments/assets/a2982a41-a85c-41a2-8e66-0d35ba954cef)

핵심 키워드: 제네릭 추상 계층(Controller·Service·Repository), 일일 수집→전처리→적재→지속학습 파이프라인, systemd timer + Docker Compose 무인 배포

### 사용자와 관리자가 하는 일

![유즈케이스 다이어그램. User는 농산물 가격 확인(소매 실제가, 도매 현재가), 농산물 상세 선택(도매 실제가, 도매 예측가, 요리 레시피), 시장 정보 확인을 합니다. Admin은 한국농수산식품유통공사와 정보 수집을 하고, 관리자 인증을 거쳐 가격 정보를 관리하며, 가격 예측은 일별·주별 예측으로 나뉩니다.](/images/projects/justick/02_usecase.png)

*유즈케이스 다이어그램입니다. 사용자는 가격을 보고, 관리자는 수집과 예측을 관리합니다.*

사용자는 작물을 골라 소매가와 도매가, 도매 예측가를 봅니다. 관리자 쪽 일은 정보 수집, 가격 정보 관리, 가격 예측이고, 이 일을 사람 대신 매일 자동으로 돌리는 것이 아래 시스템입니다.

### 매일 도는 시스템

![시스템 아키텍처. main.py가 크롤러(농넷), 전처리, DB 적재(Spring을 거쳐 MySQL), 지속학습을 차례로 실행하고, automation.sh가 Git에서 React, Spring, System 저장소를 받아 NGINX와 Docker에 반영합니다.](/images/projects/justick/01_system_architecture.png)

*시스템 아키텍처입니다. 위쪽이 데이터와 예측, 아래쪽이 배포입니다.*

매일 오전 8시에 systemd가 배치를 실행해 농넷 시세를 수집하고, 전처리해 DB에 넣고, LSTM+EWC 모델을 지속학습해 28일치 예측을 올립니다. 이어서 저장소가 바뀌었으면 React와 Spring을 다시 빌드해 반영합니다.

자세한 내용은 두 글로 나눠 적었습니다.

- [매일 도는 수집·예측 파이프라인](/posts/justick-tech-daily-pipeline/): 수집부터 배포까지의 일일 배치, 지속학습 모델과 예측 정확도
- [그래프별 API 설계](/posts/justick-tech-graph-api/): 일간·주간·월간 그래프 API 명세, 백엔드 구조와 요청 흐름

---
## 내가 맡은 것

3인 팀에서 백엔드, 데이터 처리, 시스템 구성, 배포를 맡았습니다.

- Spring Boot 3.4 · Java 21 · JPA 기반 REST API 서버를 설계하고 구현했습니다. (6개 작물 × 도매·예측·소매)
- 작물별 중복 코드를 제네릭 추상 Controller · Service · Repository로 통합했습니다.
- 일별 원본, 주별·월별 평균 등 프론트 그래프 형식에 맞춘 집계 응답을 만들었습니다.
- Selenium 크롤러와 Pandas 전처리, 백엔드 적재까지 이어지는 일일 데이터 파이프라인을 만들었습니다.
- 팀원이 실험한 LSTM+EWC 모델을 서버에서 매일 갱신하는 지속학습 운영 코드를 작성했습니다.
- Docker Compose(MySQL + Spring), NGINX 리버스 프록시, systemd timer 기반 무인 배포를 구성했습니다.

| 저장소 | 역할 | 내 작업 |
| --- | --- | --- |
| Justick_back | Spring Boot API 서버 | 코드 전체 |
| Justick_system | 크롤러 · 전처리 · 적재 · 지속학습 배치 | 코드 전체 (모델 구조는 팀 실험 결과 이식) |
| Justick_server | Docker · NGINX · systemd 설정 | 전체 |
| Justick_front | React 웹 | 그래프·페이지 오류 수정, 배포 마무리 |

---
## 기술적으로 어려웠던 점

- **같은 수정을 6개 파일에 반복하던 문제**: 작물 수만큼 반복하던 수정을 제네릭 추상 계층으로 한 곳에 모았습니다.
- **무인 실행에서 크롤러가 멈추는 문제**: 대시보드 로딩 지연을 대기·재시도로 안정화하고, 휴장일과 일요일 예측 날짜를 보정했습니다.
- **전일 대비 등락(gap) 계산 위치**: API 서버에서 하던 계산을 시계열 전체를 가진 전처리 단계로 옮겼습니다.
- **[DB 계정 평문 커밋](/posts/justick-ts-db-credential-commit/)**: 공개 저장소에 남은 DB 계정을 환경변수로 분리했습니다.

---
## 돌아보며


운영 설정은 처음부터 `.env`로 분리했지만, 로컬 설정은 "로컬이니까 괜찮다"고 넘겨 공개 저장소에 계정이 남았습니다. 공개 저장소에서는 로컬 값도 공개 값이라는 점을 프로젝트가 끝난 뒤 회고하며 알게 됐습니다.

---
title: "[딱대] 그래프별 API 설계"
published: 2026-12-11
description: "일간, 주간, 월간 그래프마다 실제값과 예측값을 몇 개씩, 어떤 모양으로 줄지 프론트와 먼저 정하고, Spring 백엔드를 그 명세에 맞춰 나눈 과정을 정리했습니다."
category: 핵심 기술
project: justick
showInBlog: true
tags: ["Spring Boot", "JPA", "API 설계"]
image: /images/projects/justick/04_class.png
draft: false
---

---
## 들어가며

딱대는 작물별 도매가를 일간, 주간, 월간 그래프로 보여 줍니다. 그래프 하나에 지난 실제값과 앞으로의 예측값이 함께 들어갑니다.

모델은 매일 28일치 예측을 내지만, 그래프마다 필요한 개수와 단위가 다릅니다. 이 글에는 구현 전에 프론트와 정한 API 명세와, 그 명세에 맞춰 나눈 백엔드 구조를 정리했습니다.

---
## 그래프별 API 명세

구현 전에 회의를 해서, 그래프마다 데이터를 어떤 모양으로 줄지 먼저 정했습니다.

| 그래프 | 실제값 | 예측값 | 필드 |
| --- | --- | --- | --- |
| 일간 | 최근 21일 (일요일, 공휴일 제외) | 앞으로 7일 | `id`, `year`, `month`, `day`, `price`, `intake`, `gap` |
| 주간 | 최근 10주 평균 | 앞으로 2주 평균 | `id`, `date`(예: 2025년 6월 1주), `price`, `intake` |
| 월간 | 12개 (주 단위 평균) | 4개 | `id`, `date`(예: 2025-06), `price`, `intake` |


예를 들어 6월 1일 기준 일간 그래프는 5월 8일부터 5월 31일까지 일요일과 공휴일을 뺀 21일을 실제값으로, 6월 2, 4, 5, 7, 9, 10, 11일을 예측값으로 보여 줍니다. 장이 서지 않는 날을 건너뛰기 때문에 예측 날짜도 띄엄띄엄 이어집니다.

`price`는 평균 가격, `intake`는 반입량, `gap`은 전일 대비 가격 차이입니다. 일간 그래프만 날짜를 `year`, `month`, `day`로 나눠 주고, 주간과 월간은 `date` 하나에 주차나 월을 담습니다.

---
## 백엔드 구조

![백엔드 아키텍처. Docker 안에 React View와 Spring(Controller, Domain, Service, Repository)이 있고, Repository는 테스트에서 H2, 운영에서 JPA로 MySQL에 붙습니다. 바깥의 Python 데이터 수집이 농넷, 서울특별시농수산식품공사, aT KAMIS에서 자료를 받아 데이터 전처리와 예측 모델을 거쳐 Spring으로 보냅니다.](/images/projects/justick/03_backend_architecture.png)

*백엔드 아키텍처입니다. 데이터 수집과 예측은 Python, API는 Spring이 맡습니다.*

Spring은 Controller, Service, Domain, Repository로 나눴습니다. 테스트는 H2, 운영은 JPA로 MySQL에 붙습니다. 데이터를 넣는 쪽은 Python 배치이고, 자세한 흐름은 [매일 도는 수집·예측 파이프라인](/posts/justick-tech-daily-pipeline/)에 적었습니다.

![클래스 다이어그램. 추상 클래스 AgriculturalPrice(id, year, month, day, averagePrice, intake, grade)를 Cabbage와 CabbagePredict가 상속하고, CabbagePredict는 Monthly, Weekly, Daily 중 하나의 Types를 가집니다. 등급 Grade는 SPECIAL과 HIGH입니다. CabbageController가 CabbageService에, CabbageService가 CabbageRepository에 의존하고, 요청은 AgriculturalRequest를 상속한 CabbageRequest로 받습니다.](/images/projects/justick/04_class.png)

*배추를 예로 든 클래스 다이어그램입니다. 다른 작물도 같은 모양입니다.*

가격 데이터는 추상 클래스 `AgriculturalPrice`에 날짜, 평균가, 반입량, 등급(`SPECIAL`, `HIGH`)을 두고 작물별 클래스가 상속합니다. 예측값은 `CabbagePredict`처럼 따로 두고, 일간, 주간, 월간 중 어느 예측인지 `Types`로 구분합니다.

`CabbageService`에는 최근 일별 데이터, 주별 평균, 월별 평균을 만드는 메서드가 있고, `CabbageController`는 이것을 등급별로 나눠 내보냅니다. 그래프 명세의 세 가지 모양이 Service 메서드 세 개로 그대로 옮겨진 셈입니다.

이렇게 작물마다 같은 모양이 6번 반복되어서, 나중에 Controller, Service, Repository를 제네릭 추상 계층으로 합쳤습니다.

---
## 요청 흐름

![시퀀스 다이어그램. React에서 작물을 선택하면 Controller, Service, Request를 거쳐 MySQL에 Query를 보내고, 반환된 데이터를 Service에서 정제해 response로 돌려줍니다. 날짜를 선택하면 Service가 날짜별 데이터 처리를 해서 돌려줍니다.](/images/projects/justick/05_sequence.png)

*시퀀스 다이어그램입니다. 작물을 고를 때와 날짜를 고를 때 두 번 요청이 오갑니다.*

사용자가 작물을 고르면 React가 작물 데이터를 요청하고, Service가 DB에서 받은 값을 정제해 돌려줍니다. 날짜를 고르면 같은 경로로 다시 요청하고, 이번에는 Service가 날짜별로 데이터를 처리해 돌려줍니다. 평균을 내는 일과 날짜별 처리는 서버에서 합니다.

---
## 마치며

그래프마다 실제값과 예측값을 몇 개씩, 어떤 필드로 줄지 구현 전에 프론트와 정해 두고, 백엔드는 그 명세에 맞춰 Service 메서드를 나눴습니다.

다만 이 명세를 작물마다 Controller, Service, Repository로 반복해 구현하면서 같은 코드가 6벌 생겼고, 이것이 나중에 제네릭 추상 계층으로 합친 이유가 되었습니다.

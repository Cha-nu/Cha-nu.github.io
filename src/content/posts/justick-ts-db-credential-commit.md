---
title: "[딱대] DB 계정 평문 커밋"
published: 2026-12-06
description: "공개 저장소의 application.yml에 DB 계정이 평문으로 남아 있었습니다. 이력을 지우는 대신 값을 환경변수로 분리하고, 유출된 값은 교체하는 쪽으로 정리했습니다."
category: 트러블슈팅
project: justick
showInBlog: true
tags: ["Spring Boot", "보안", "Git"]
image: /images/justick-ts-db-credential-commit/01_before.png
draft: false
---

> **한 줄 요약**: 공개 저장소에 `root` / `12345`가 2025년 4월부터 약 1년 8개월 동안 올라가 있었습니다. 지우지 않고, 고친 커밋을 이력으로 남겼습니다.

---
## 증상

프로젝트가 끝난 뒤 코드를 회고하다가 `application.yml`에 DB 계정이 그대로 있는 것을 발견했습니다. 저장소는 공개 상태였고, 값은 [2025년 4월 13일 커밋](https://github.com/Cha-nu/Justick_back/commit/c083159)부터 들어 있었습니다.

![수정 전 구조도. 공개 저장소의 application.yml에 계정이 평문으로 있고, 누구나 clone으로 값을 가져갈 수 있습니다](/images/justick-ts-db-credential-commit/01_before.png)

주황색이 값이 새는 경로입니다. 운영 서버는 `.env`의 값으로 덮어써서 yml 값을 직접 쓰지는 않았지만, 저장소를 받은 사람은 누구나 계정을 볼 수 있었습니다.

```yaml
# ❌ 수정 전 (main 설정)
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/justick
    username: root
    password: 12345
```

테스트 설정(`src/test/resources/application.yml`)에도 같은 비밀번호가 들어 있었습니다.

---
## 원인

운영 설정만 신경 쓰고 로컬 설정은 "로컬이니까 괜찮다"고 넘겼습니다. 운영은 Docker Compose가 `.env`에서 읽은 `SPRING_DATASOURCE_*` 환경변수로 yml 값을 덮어쓰는 구조라 안전하다고 생각했습니다.

하지만 공개 저장소에서는 로컬 값도 공개 값입니다. 위험한 지점은 세 곳이었습니다.

- 로컬과 운영 비밀번호가 같으면 운영 계정이 그대로 공개됩니다.
- 계정이 `root`라서 유출되면 DB 전체 권한이 넘어갑니다.
- MySQL이 `network_mode: host`로 떠 있어, 공유기 설정에 따라 3306 포트가 외부에 열릴 수 있었습니다.

---
## 해결

### 이력은 지우지 않았습니다

처음에는 `git filter-repo`로 이력에서 비밀번호를 지우는 방법을 생각했습니다. 그러나 공개 저장소에 한 번 올라간 값은 clone, fork, 캐시에 이미 남았을 수 있어, 이력을 다시 써도 유출은 되돌릴 수 없습니다.

| 방법 | 유출된 값 | 자동 배포(`git pull`) | 실수 기록 |
| --- | --- | --- | --- |
| 이력 재작성 + force push | 이미 퍼진 사본은 그대로 | 커밋 해시가 바뀌어 깨짐 | 사라짐 |
| 고친 커밋 추가 + 비밀번호 교체 | 교체로 무효화 | 그대로 동작 | 남음 |

그래서 <strong>값을 무효화하고, 고친 커밋을 이력으로 남기는 쪽</strong>을 골랐습니다.

### 값은 환경변수로만 받습니다

```yaml
# ✅ 수정 후 (main 설정)
spring:
  config:
    import: optional:classpath:application-local.yml   # gitignore된 로컬 값
  datasource:
    url: ${DB_URL}
    username: ${DB_USERNAME}
    password: ${DB_PASSWORD}   # 기본값 없음: 값이 없으면 기동 단계에서 실패
```

- 로컬 값은 `application-local.yml`에 두고 `.gitignore`에 넣었습니다. 저장소에는 예시 파일(`application-local.yml.example`)만 올렸습니다.
- 비밀번호에 기본값을 두지 않았습니다. 환경변수가 빠지면 조용히 엉뚱한 값으로 접속하지 않고 바로 실패합니다.
- 테스트 설정도 같은 방식으로 바꿨습니다.

수정 커밋: [보안: application.yml의 평문 DB 자격증명 제거 (`f073224`)](https://github.com/Cha-nu/Justick_back/commit/f0732247ad01409a9a0ee3c0f4d6e4197e0f0e7e)

---
## 결과

![수정 후 구조도. 저장소에는 변수 이름만 있고, 로컬은 application-local.yml, 운영은 .env에서 값을 넣습니다](/images/justick-ts-db-credential-commit/02_after.png)

저장소에는 변수 이름만 남고, 실제 값은 각 환경에만 있습니다. 주황색 경로가 사라졌습니다.

| 구분 | 수정 전 | 수정 후 |
| --- | --- | --- |
| 저장소의 자격증명 | `root` / `12345` 평문 | `${DB_PASSWORD}` 변수 이름만 |
| 로컬 값 | `application.yml` | gitignore된 `application-local.yml` |
| 값이 빠졌을 때 | yml의 평문 값으로 접속 | 기동 단계에서 실패 |

---
## 배운 점

- 로컬 설정이라도 공개 저장소에 올리면 누구나 볼 수 있다는 것을 깨달았습니다. 다음에는 로컬 값도 처음부터 저장소 밖에 두어야겠습니다.
- 커밋 기록을 지우는 것보다 비밀번호를 바꾸는 것이 먼저라는 것을 알게 되었습니다. 다음에 값이 올라간 것을 발견하면 값부터 바꿔야겠습니다.
- 조심하는 것만으로는 놓칠 수 있었습니다. gitleaks 같은 시크릿 스캐너를 pre-commit 훅으로 돌리는 방식이 있는 것을 알게 되었고, 다음 프로젝트부터는 커밋 전에 돌려야겠습니다.

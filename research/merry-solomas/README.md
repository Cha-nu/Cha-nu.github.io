# merry-solomas

개발일지 `merry-solomas-2026-12-25-christmas-action`의 측정에 쓴 자동 시험 스크립트입니다. 게임 프로젝트가 있어야 돌아가며, 게임 코드는 이 저장소에 없습니다.

```bash
# 게임 프로젝트 폴더에서. user://shots/ 폴더가 먼저 있어야 화면이 저장됩니다.
godot --path . --resolution 1280x720 --script <이 폴더>/autotest.gd -- weigh          # 장면별 그리기 호출
LITE=1 godot --path . --resolution 1280x720 --script <이 폴더>/autotest.gd -- weigh   # 웹용 가벼운 설정
```

도시 장면의 그리기 호출 기록 (RTX 2070, 1280x720)

| 시점 | 설정 | 그리기 호출 |
| --- | --- | --- |
| 줄이기 전 | 기본 | 2,984 |
| 줄인 뒤 | 웹용 가벼운 설정 | 631 |

- 두 값은 설정이 다릅니다. 줄이기 전 코드는 남아 있지 않아 그 값은 다시 낼 수 없습니다.

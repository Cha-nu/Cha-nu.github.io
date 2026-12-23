# nightreign-7h-review

엘든 링 밤의 통치자 7시간 플레이 후기 (`src/content/posts/nightreign-7h-review.md`) 글의 그림과 수치.

직접 잰 값은 없습니다. 외부 자료의 숫자를 `make_figs.py`에 옮겨 적고, 합계와 비율만 계산했습니다.

| 그림 | 자료 |
| --- | --- |
| `03_level_cost.png` | [Shacknews 레벨별 룬 표](https://www.shacknews.com/article/144459/max-level-rune-requirements-elden-ring-nightreign) (2025-05-29). [eldenring.wiki.gg](https://eldenring.wiki.gg/wiki/Nightreign:Level)는 레벨 4 비용이 1룬 적어 합계가 513,115입니다. |
| `04_day_timeline.png` | [eldenring.wiki.gg Night's Tide](https://eldenring.wiki.gg/wiki/Night%27s_Tide) (4:30, 11:00), [Mobalytics](https://mobalytics.gg/elden-ring-nightreign/guides/day-length) (구간 길이 3분, 3분 30초, 3분) |
| `05_players.png` | [SteamCharts](https://steamcharts.com/app/2622380) 월별 평균, 2026-12-23 확인 |
| `01_title.png`, `02_map.png` | 운영자가 찍은 화면 (2026-12-21). `02_map.png`는 다른 플레이어의 이름표를 흐리게 했습니다. |

```bash
python make_figs.py     # fig/ 에 그림, 표준 출력에 본문 수치
```

원본 화면(`shot_a.png`, `shot_b.png`)은 닉네임이 보여서 저장소에 올리지 않습니다.

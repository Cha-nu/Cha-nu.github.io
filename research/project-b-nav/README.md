# project-b-nav

[ProjectB] 적 길찾기와 장애물 회피 (`src/content/posts/project-b-2026-12-22-enemy-pathfinding.md`) 글의 그림과 수치.

수치는 모두 언리얼판(ProjectM)의 길찾기 점검 모드가 남긴 기록에서 나온다. 점검 코드는 `Source/ProjectM/MorseGameWorld.cpp`의 `AMorseGame::NavTest`.

## 1. 게임에서 기록 남기기

```bash
UE="<UE_5.9>/Engine/Binaries/Win64/UnrealEditor.exe"
P="<ProjectM>/ProjectM.uproject"
BASE="$UE $P /Game/Map/Basic -game -windowed -resx=1600 -resy=900 -morseshot -morsenavseed=4242"

# 건물 뒤 장면 (화면 3장씩). 방식 0 = 직선, 1 = 눈앞 회피만, 2 = 길찾기 + 회피
SP="1945,840/1965,840/1985,840/2005,840/2025,840/1955,880/1995,880/2015,880"
for m in 0 1 2; do
  $BASE -morsenav=$m -morsenavname=wall$m -morsenavat=1985,450 -morsenavsp=$SP -morsenavshots=0.5,5,10 -morsenavdur=12 -morsenavcam=1.7
done
# 격자와 흐름장을 화면에 그린 것
$BASE -morsenav=2 -morsenavname=wallviz -morsenavat=1985,450 -morsenavsp=$SP -morsenavshots=0.5,3,5 -morsenavdur=6 -morsenavcam=1.7 -morsenavviz

# 맵 전체: 150 단위 간격으로 적을 세우고 가운데로 보낸다 (도착한 적은 치운다)
for m in 0 1 2; do
  $BASE -morsenav=$m -morsenavname=map$m -morsenavat=1500,1500 -morsenavgrid=150 -morsenavpark -morsenavarr=40 -morsenavdur=50
  $BASE -morsenav=$m -morsenavname=mapsus$m -morsenavgoal=sus -morsenavat=1500,1500 -morsenavgrid=150 -morsenavpark -morsenavarr=40 -morsenavdur=80
done
```

- 기록: `<ProjectM>/Saved/NavTest/<이름>.json` → 이 폴더의 `data/`로 복사한다.
- 화면: `<ProjectM>/Saved/Screenshots/nav_<이름>_<번호>.png`
- 요약 한 줄이 로그에 `MORSE nav end: ...`로 남는다.

기록에 들어 있는 것: 맵의 지형물, 막힌 칸 격자 두 겹(`blk0`, `blk1`), 보병용 흐름장(`flow0`), 적마다 출발점 · 0.1초 간격으로 지나간 길 · 도착 시각(`arrive`, 못 왔으면 -1) · 걸은 거리(`len`) · 막혀 있던 시간(`stuck`).

## 2. 그림과 표의 수치

```bash
python make_figs.py shots fig > fig/stats.txt
```

`shots/`는 글에 쓴 화면만 `<ProjectM>/Saved/Screenshots`에서 복사해 둔 것이다. `fig/`에 그림이 생기고, 글의 표에 쓴 수치가 `fig/stats.txt`에 남는다. 이번 실행의 요약 로그는 `data/runs.log`. 글에 쓰는 그림은 `public/images/devlog/project-b/2026-12-22/`로 복사한다.

## 조건

- 맵: 스테이지 1, 시드 4242 (사막, 지형물 248개). 맵은 3000 × 3000 단위, 1 단위 = 6cm.
- 적: 돌격 보병 `ru` (속도 76 단위/초, 몸 반경 9). 수색 이동은 속도의 60%.
- 점검 동안 플레이어는 제자리에 서서 쏘지 않고, 증원은 오지 않는다. 추격 점검에서는 적의 추격 상태가 풀리지 않게 잡아 둔다 (평소에는 7초 동안 못 보면 수색으로 바뀐다).
- 도착 기준: 건물 뒤 장면은 플레이어에게서 60 단위 안, 맵 전체는 40 단위 안.

## 3. 고친 것의 전후 비교

```bash
# 격자: 칸 한가운데만 보던 예전 격자로 맵 전체를 다시 돌린다 (data/map2old.json)
$BASE -morsenav=2 -morsenavname=map2old -morsenavfix=0 -morsenavat=1500,1500 -morsenavgrid=150 -morsenavpark -morsenavarr=40 -morsenavdur=50

# 병사 모델: 경계 처리를 끄고(0) 켠(1) 채로 다섯 번씩. 로그의 `MORSE nav shot` 줄에 tiny_bounds(경계 50cm 미만인 몸의 수)와 player_drawn 이 남는다
for i in 1 2 3 4 5; do for v in 0 1; do
  $BASE -morsenav=1 -morsenavname=body${v}_$i -morsebodyfix=$v -morsenavat=1985,450 -morsenavsp=$SP -morsenavshots=0.5,10 -morsenavdur=11 -morsenavcam=1.7
done; done

# 총을 쥔 손: 왼쪽 옆에서 가까이. go_ = 예전(왼팔 처리 끔, 원본 메시), gn_ = 지금. 로그의 `MORSE grip shot` 줄에 간격(cm)이 남는다
for w in "ar1 ru" "rail1 rf" "lmg1 sh"; do set -- $w
  G="-morsenav=2 -morsenavweapon=$1 -morsenavtype=$2 -morsenavat=1985,380 -morsenavsp=1720,380 -morsenavcam=0.13 -morsenavpitch=28 -morsenavshots=1.2 -morsenavdur=1.6"
  $BASE $G -morsenavname=gn_$1
  $BASE $G -morsenavname=go_$1 -morsegrip=0 -morsegripmesh=0
done
```

쥔 손 메시는 `<ProjectM>/Tools/grip_hands.py`와 에디터 명령 `Morse.GripHands dump | apply`로 만든다. 손 정점(`data/hands.json`)과 접은 결과(`data/curl.json`)를 여기에 복사해 두었다.

측정값 (시드 4242):

- 병사 모델: 끈 쪽은 5회 모두 0.5초 시점에 9구 전부 경계 2cm, 플레이어 안 그려짐. 켠 쪽은 5회 모두 경계 129cm. 끈 쪽도 10초 시점에는 5회 모두 회복돼 있었다.
- 손 간격: 예전 16.9 / 19.0 / 29.0 cm (ar1 / rail1 / lmg1, 손목 기준) → 지금 0.0 / 0.0 / 3.3 cm (쥔 자리 기준). 적은 18.3 → 0.0 cm.

## 4. 바뀌었을 때만 다시 만들기 (비용 비교)

`-morsenavlazy=0`은 예전처럼 격자를 1초, 흐름장을 0.25초마다 다시 만든다. 1(기본)은 지형이 바뀌었을 때와 플레이어가 다른 칸으로 갔을 때만 만든다. 로그의 `MORSE nav cost` 줄에 만든 횟수(`grid_n`, `flow_n`, 겹마다 1회로 센다), 쓴 시간의 합, 1초당 시간(`total_ms_per_s`), 끝났을 때 격자와 흐름장의 CRC(`blk_hash`, `flow_hash`)가 남는다.

```bash
for z in 0 1; do
  # 서 있는 플레이어
  $BASE -morsenav=2 -morsenavlazy=$z -morsenavname=lz_stand$z -morsenavat=1500,1500 -morsenavgrid=150 -morsenavpark -morsenavarr=40 -morsenavdur=50
  # 걷는 플레이어: 반지름 120 단위의 원을 초속 110 단위로
  $BASE -morsenav=2 -morsenavlazy=$z -morsenavname=lz_walk$z -morsenavat=1500,1500 -morsenavgrid=150 -morsenavpark -morsenavarr=40 -morsenavdur=50 -morsenavwalk=120,110
  # 2초에 (1985,650) 둘레 160 단위 안의 지형물을 부순다
  $BASE -morsenav=2 -morsenavlazy=$z -morsenavname=lz_break$z -morsenavat=1985,450 -morsenavsp=$SP -morsenavdur=12 -morsenavcam=1.7 -morsenavbreak=2,1985,650,160
done
```

이번 실행의 로그 줄은 `data/lazy.log`.

# project-b-nav-u

[ProjectB] ㄷ자 지형 길찾기 점검 (`src/content/posts/project-b-2026-12-23-u-shape-pathfinding.md`) 글의 그림과 수치.

수치는 모두 언리얼판(ProjectM)의 길찾기 점검 모드가 남긴 기록에서 나온다. 점검 코드는 `Source/ProjectM/MorseGameWorld.cpp`의 `AMorseGame::NavTest`. 점검 모드 자체의 설명은 `research/project-b-nav/README.md`.

이번에 점검 모드에 더한 옵션:

- `-morsenavu=<dx>,<dy>,<폭>,<깊이>,<방향>` : 플레이어 자리에서 (dx, dy) 떨어진 곳을 한가운데로 ㄷ자 벽을 세운다. 폭·깊이는 안쪽 치수, 방향 0\~3은 트인 쪽(+x, +y, -x, -y. 화면에서는 오른쪽, 아래, 왼쪽, 위). 그 둘레에 있던 지형물은 치운다.
- `-morsenavrel` : `-morsenavsp`의 자리를 플레이어 자리에서 잰다.
- `-morsenavtype`으로 고른 적은 그 스테이지에서 아직 안 풀린 종류여도 그대로 세운다.

## 1. 게임에서 기록 남기기

```bash
UE="<UE_5.9>/Engine/Binaries/Win64/UnrealEditor.exe"
P="<ProjectM>/ProjectM.uproject"
BASE="$UE $P /Game/Map/Basic -game -windowed -resx=1600 -resy=900 -morseshot -morsenavseed=4242 -morsenavat=1500,1500 -morsenavcam=1.7"

# A. 플레이어가 ㄷ자 뒤(막힌 쪽 바깥)에 있고 적은 트인 쪽에서 온다. 방식 0 = 직선, 1 = 눈앞 회피만, 2 = 길찾기 + 회피
SP="480,-150/480,-90/480,-30/480,30/480,90/480,150/560,-150/560,-90/560,-30/560,30/560,90/560,150/260,-50/260,50/230,-260/230,260"
A="-morsenavu=230,0,300,220,0 -morsenavrel -morsenavsp=$SP -morsenavarr=40 -morsenavshots=0.5,4,9,19"
for m in 0 1 2; do $BASE -morsenav=$m -morsenavname=uA$m $A -morsenavdur=20; done
$BASE -morsenav=2 -morsenavname=uAviz $A -morsenavdur=20 -morsenavviz        # 격자와 흐름장을 화면에 그린 것
# 수색 이동(A*). uAsus1만 30초
$BASE -morsenav=0 -morsenavname=uAsus0 -morsenavgoal=sus $A -morsenavdur=20
$BASE -morsenav=1 -morsenavname=uAsus1 -morsenavgoal=sus $A -morsenavdur=30
$BASE -morsenav=2 -morsenavname=uAsus2 -morsenavgoal=sus $A -morsenavdur=20

# B. 플레이어가 ㄷ자 안에 있고 적은 반경 420의 원 위 16곳에서 온다 (1곳은 지형물과 겹쳐 15명)
for m in 0 1 2; do $BASE -morsenav=$m -morsenavname=uB$m -morsenavu=-60,0,300,220,0 -morsenavring=420,16 -morsenavarr=40 -morsenavshots=0.5,4,9,19 -morsenavdur=20; done

# 전차 (A와 같은 ㄷ자). 전차는 플레이어에게서 180 안으로 오지 않으므로 도착 기준을 185로 둔다
TK="-morsenavtype=tk -morsenavu=230,0,300,220,0 -morsenavrel -morsenavarr=185"
for m in 0 1 2; do $BASE -morsenav=$m -morsenavname=uAtk$m $TK -morsenavsp=520,-120/520,0/520,120/300,0 -morsenavshots=0.5,15,30,44 -morsenavdur=45; done
# ㄷ자 안, 벽 너머 170 거리와 200 거리에 전차 한 대씩
$BASE -morsenav=2 -morsenavname=uAtkIn2 $TK -morsenavsp=170,0 -morsenavdur=15
$BASE -morsenav=2 -morsenavname=uAtkIn2b $TK -morsenavsp=200,0 -morsenavdur=30

# 전차가 멈추는 조건에 시야 검사를 넣은 뒤 (MorseGameSim.cpp) 같은 장면을 다시 돌린 것: 이름 끝에 f
for m in 0 1 2; do $BASE -morsenav=$m -morsenavname=uAtk${m}f $TK -morsenavsp=520,-120/520,0/520,120/300,0 -morsenavshots=0.5,15,30,44 -morsenavdur=45; done
$BASE -morsenav=2 -morsenavname=uAtkIn2f $TK -morsenavsp=170,0 -morsenavshots=0.5,29 -morsenavdur=30
```

- 기록: `<ProjectM>/Saved/NavTest/<이름>.json` → 이 폴더의 `data/`로 복사한다.
- 화면: `<ProjectM>/Saved/Screenshots/nav_<이름>_<번호>.png` → 글에 쓴 것만 `shots/`로 복사한다.
- 실행마다 로그에 남는 요약 줄(`MORSE nav U / setup / end`)을 `data/runs.log`에 모았다.

## 2. 그림과 표의 수치

```bash
python make_figs.py shots fig > fig/stats.txt
```

`fig/`에 그림이 생기고, 글의 표에 쓴 수치가 `fig/stats.txt`에 남는다. 글에 쓰는 그림은 `public/images/devlog/project-b/2026-12-23/`로 복사한다.

`stats.txt`의 항목: `arrived` 도착 수, `mean_t`·`max_t` 도착 시각의 평균과 최대(초), `stuck_mean` 막혀 있던 시간 평균(초), `len` 도착한 적이 걸은 거리 평균, `detour` 걸은 거리 ÷ (출발 때 직선 거리 − 도착 기준 거리), `entered_pocket` 바깥에서 출발해 한 번이라도 ㄷ자 안에 들어간 수, `trail` 지나간 길의 길이(도착 판정 뒤에 움직인 것 포함), `end_in_pocket` 끝났을 때 ㄷ자 안에 있던 수, `end_wall_between` 끝났을 때 플레이어와의 직선이 ㄷ자 벽에 걸린 수, `via_up`·`via_down` 위쪽·아래쪽 팔 바깥으로 돈 수.

## 조건

- 맵: 스테이지 1, 시드 4242. 플레이어는 (1500, 1500). 1 단위 = 6cm.
- ㄷ자: 안쪽 폭 300 × 깊이 220 단위, 벽 두께 20, 높이 24 (시야와 탄환을 막는 높이), 80 단위 이하 토막 11개. 트인 쪽은 +x.
- 적: 돌격 보병 `ru` (속도 76 단위/초, 몸 반경 9), 전차 `tk` (속도 32 단위/초, 몸 반경 24). 수색 이동은 속도의 60%.
- 점검 동안 플레이어는 제자리에 서서 쏘지 않고, 적도 쏘지 않는다. 도착한 적은 치우지 않는다.
- 장면마다 한 번씩 돌린 값이다. 게임 인스턴스를 두 개씩 동시에 돌렸고, 실행마다 프레임 간격이 달라 값이 조금씩 다르다 (같은 조건인 uA2와 uAviz의 평균 도착이 8.03초와 7.98초).

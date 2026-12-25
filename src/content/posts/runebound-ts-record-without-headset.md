---
title: "[Runebound] VR 기기 없이 플레이 영상 녹화"
published: 2026-12-12
description: "헤드셋을 반납해 플레이 영상을 찍을 수 없었습니다. 빌드를 Meta XR Simulator에 붙여 실행했고, 원본 없이 BepInEx로 녹화용 치트를 주입했습니다."
category: 트러블슈팅
project: runebound
tags: ["Unity", "OpenXR", "VR"]
draft: false
---

> **한 줄 요약**: OpenXR 빌드는 런타임만 바꾸면 헤드셋 없이도 돌아갑니다. 다만 관리자 권한으로 실행하면 OpenXR 로더가 `XR_RUNTIME_JSON`을 무시하므로, 레지스트리의 활성 런타임을 바꿔야 했습니다. 패드로는 플레이가 어려워, 원본 프로젝트 없이 BepInEx로 녹화용 치트를 넣었습니다.

---
## 증상

프로젝트가 끝나고 Meta Quest를 반납한 뒤에야 플레이 영상이 없다는 것을 알았습니다. 남은 것은 Windows 빌드(`Runebound.exe`)뿐이었습니다. 빌드를 그냥 실행하면 게임 창은 뜨지만 VR 화면이 나오지 않았고, `Player.log`에는 런타임을 찾지 못했다는 오류가 남았습니다.

```text
[XR] xrCreateInstance: XR_ERROR_RUNTIME_UNAVAILABLE
[Subsystems] Failed to initialize subsystem OpenXR Display [error: 1]
```

---
## 원인

### 빌드는 OpenXR로 헤드셋과 이야기합니다

빌드의 `Runebound_Data/Plugins/x86_64`에는 `openxr_loader.dll`과 `UnityOpenXR.dll`이 들어 있습니다. 게임은 헤드셋과 직접 통신하지 않고, OpenXR 로더가 고른 **런타임(runtime)** 과 통신합니다. 로더는 런타임을 이 순서로 찾습니다.

1. 환경변수 `XR_RUNTIME_JSON`이 가리키는 런타임 매니페스트(JSON)
2. 레지스트리 `HKLM\SOFTWARE\Khronos\OpenXR\1`의 `ActiveRuntime`

이 PC의 `ActiveRuntime`은 Oculus 런타임(`C:\Program Files\Oculus\Support\oculus-runtime\oculus_openxr_64.json`)을 가리키고 있었는데, 그 파일은 이미 지워진 상태였습니다. 그래서 게임이 붙을 런타임이 없었습니다.

반대로 생각하면, 헤드셋 대신 가짜 헤드셋을 흉내 내는 런타임을 연결하면 소스를 고치지 않고도 빌드를 돌릴 수 있습니다.

---
## 해결

### Meta XR Simulator를 런타임으로 씁니다

[Meta XR Simulator](https://developers.meta.com/horizon/documentation/unity/xrsim-intro/)는 Quest 헤드셋과 Touch 컨트롤러를 흉내 내는 OpenXR 런타임입니다. 공식 문서에 따르면 Unity 프로젝트가 아닌 OpenXR 앱도 실행할 수 있고, Xbox 컨트롤러를 입력 장치로 쓸 수 있습니다.

처음 받은 Unity 패키지(`com.meta.xr.simulator` 76.0.0)에는 에디터 스크립트만 있고 런타임은 없었습니다. 패키지의 `Installer.cs`를 읽어 보니 런타임 zip을 따로 받아 `%LOCALAPPDATA%\MetaXR\MetaXrSimulator\76`에 푸는 구조였습니다. 같은 주소에서 zip(약 176MB)을 받아 같은 위치에 풀었습니다.

```json
// meta_openxr_simulator.json: 로더가 읽는 런타임 매니페스트
{
    "file_format_version": "1.0.0",
    "runtime": {
        "name": "Meta OpenXR Simulator",
        "library_path": ".\\SIMULATOR.dll"
    }
}
```

### 환경변수는 무시됐습니다

시스템 설정을 건드리지 않으려고, 게임 프로세스에만 환경변수를 거는 배치 파일을 먼저 만들었습니다.

```bat
:: ❌ 이 PC에서는 동작하지 않음
set XR_RUNTIME_JSON=%LOCALAPPDATA%\MetaXR\MetaXrSimulator\76\meta_openxr_simulator.json
start "" "%~dp0Runebound.exe"
```

결과는 같은 `XR_ERROR_RUNTIME_UNAVAILABLE`였습니다. 로더 디버그 출력(`XR_LOADER_DEBUG=all`)을 켜니 이유가 그대로 나왔습니다.

```text
Environment variable XR_RUNTIME_JSON is being ignored due to running from an elevated context.
```

OpenXR 로더는 관리자 권한(높은 무결성 수준)으로 실행된 프로세스에서 이 환경변수를 읽지 않습니다. 이 PC는 UAC가 꺼져 있어(`EnableLUA = 0`) 탐색기에서 더블클릭해도 모든 프로그램이 관리자 권한으로 실행됩니다. 그래서 환경변수 방식은 이 PC에서 쓸 수 없었습니다.

| 방법 | 범위 | UAC가 꺼진 PC | 선택 |
| --- | --- | --- | --- |
| `XR_RUNTIME_JSON` 환경변수 | 게임 프로세스만 | 로더가 무시함 | |
| 레지스트리 `ActiveRuntime` 변경 | 시스템 전체 | 동작 | ✅ |

### 레지스트리의 활성 런타임을 바꿉니다

시뮬레이터 폴더에 들어 있는 `activate_simulator.ps1`을 실행했습니다. 이 스크립트는 이전 값을 `PreviousActiveRuntime`에 남겨 두고, `ActiveRuntime`을 시뮬레이터 매니페스트로 바꿉니다.

```powershell
powershell -ExecutionPolicy Bypass -File C:/Users/<사용자>/AppData/Local/MetaXR/MetaXrSimulator/76/activate_simulator.ps1
# OpenXR ActiveRuntime set to Meta XR Simulator: ...\76\meta_openxr_simulator.json
```

헤드셋을 다시 쓸 때는 같은 폴더의 `deactivate_simulator.ps1`로 되돌립니다. 이 PC는 백업된 이전 값도 지워진 Oculus 런타임이라, 헤드셋을 쓸 때는 Meta Quest Link 앱에서 런타임을 다시 활성화해야 합니다.

---
## 결과

빌드를 그대로 실행하니 게임 창 제목이 `Meta XR Simulator`로 바뀌었고, `Player.log`에 런타임 정보가 찍혔습니다.

```text
[XR] Runtime Name: Meta XR Simulator
[XR] Runtime Version: 1.76.0
[XR] Spec Version: 1.1.45
```

| 구분 | 변경 전 | 변경 후 |
| --- | --- | --- |
| `ActiveRuntime` | 지워진 Oculus 런타임 | Meta XR Simulator 76 |
| `xrCreateInstance` | `XR_ERROR_RUNTIME_UNAVAILABLE` | 성공 |

소스 수정이나 재빌드 없이, 예전 빌드를 그대로 실행했습니다.

---
## 두 번째 문제: 패드로는 플레이하기 어렵습니다

### 증상

실행은 됐지만 Xbox 컨트롤러로는 촬영할 만큼 플레이하기 어려웠습니다. 이 게임은 컨트롤러를 휘둘러 지팡이를 가져오고, 허공에 룬을 그려 마법을 쓰고, 보스 3명을 잡아 문을 연 뒤 마지막 전투를 하는 구조입니다. 스틱 두 개로 머리와 두 손을 움직이며 룬까지 그리기는 무리였습니다.

원본 Unity 프로젝트는 저장 공간이 부족해 지운 상태였습니다. 코드를 고쳐 다시 빌드할 수 없었습니다.

### 해결: 빌드에 녹화용 치트를 주입했습니다

빌드는 IL2CPP라 C# 코드가 네이티브 코드로 바뀌어 있습니다. 그래도 [BepInEx](https://github.com/BepInEx/BepInEx) 6(IL2CPP판)을 쓰면 빌드 밖에서 C# 플러그인을 넣을 수 있습니다. BepInEx는 첫 실행 때 게임의 메타데이터(`global-metadata.dat`, v31)로 C# 바인딩 DLL을 만들어 줍니다. 플러그인은 이 바인딩을 참조해 게임 클래스를 그대로 호출합니다.

| 방법 | 원본 필요 | 게임 파일 수정 | 선택 |
| --- | --- | --- | --- |
| 원본에 치트 추가 후 재빌드 | 필요 | 새 빌드 | |
| BepInEx 플러그인 주입 | 불필요 | 없음 (파일만 추가) | ✅ |

바인딩을 디컴파일해 쓸 만한 메서드를 찾았습니다. FPS Microgame에서 가져온 `Health`에는 `Invincible`과 `Kill()`이 있었습니다. 룬을 인식한 뒤 마법을 쏘는 `VRRuneDrawer.CastMagic(string gestureName, float score)`도 그대로 남아 있었습니다. 룬 이름만 알면 그리지 않고도 시전할 수 있습니다.

```csharp
// ✅ 선택한 룬을 그리지 않고 바로 시전
var staff = Object.FindFirstObjectByType<VRRuneDrawer>();
string rune = staff.spellBook[_spellIndex].RuneName;   // "five point star", "Circle", ...
staff.CastMagic(rune, 1f);
```

| 키 | 기능 |
| --- | --- |
| F1 | 플레이어 무적 |
| F2 | 시선 방향에서 가장 가까운 적 처치 |
| F3 | 일반 몬스터 전부 처치 (보스는 남김) |
| F5 / F6·F7 | 지팡이를 오른손으로 가져오기 / 마법 선택·시전 |
| F8 / F12 | 다음 씬으로 이동 / 상태 글씨 숨기기 |

### 플러그인을 넣으며 막힌 곳

- <strong>키 입력이 안 먹었습니다.</strong> 처음에는 Input System의 `Keyboard.current`로 키를 읽었는데 반응이 없었습니다. Win32 `GetAsyncKeyState`로 바꿨지만 짧게 누른 키는 여전히 놓쳤습니다. 키가 두 프레임 사이에 눌렸다 떼어지면 "지금 눌림" 비트(`0x8000`)에 잡히지 않았기 때문입니다. "마지막 확인 이후 눌림" 비트(`0x0001`)도 함께 보도록 고쳤습니다. 다른 창에서 F키를 눌러도 치트가 켜지지 않도록, 게임 창이 앞에 있을 때만 반응하게 했습니다.
- <strong>무적을 문에도 걸었습니다.</strong> 처음에는 "적이 아닌 `Health`"를 플레이어로 봤는데, 부술 수 있는 문(`Wall BayDoor`)도 `Health`를 갖고 있었습니다. XR 카메라를 자식으로 가진 `Health`만 플레이어로 보도록 고쳤습니다.
- <strong>적을 한 번에 다 잡으니 게임이 끝났습니다.</strong> F3으로 보스까지 처치하자 목표가 모두 달성돼 바로 `You WIN` 화면으로 넘어갔습니다. 촬영할 보스전이 사라지므로, 이름에 `Boss`가 들어간 적은 F3에서 빼고 F2로만 잡게 했습니다.

### 화면이 오른쪽으로 치우친 이유

녹화하려고 보니 게임 화면이 창 오른쪽으로 치우쳐 있었습니다. 처음에는 한쪽 눈 화면이 그대로 나와서라고 생각했습니다. 그런데 창을 캡처해 보니 시뮬레이터의 설정 패널(Settings, Inputs, Graphics, Record & Replay)이 창 왼쪽 절반을 차지하고 있었습니다. 패널을 닫으면 게임 화면이 창을 채웁니다.

<!-- 확인 필요: 녹화한 영상 -->

---
## 배운 점

- OpenXR 빌드는 헤드셋이 아니라 런타임에 묶여 있다는 것을 알게 됐습니다. 런타임만 바꾸면 소스를 고치지 않고 다른 장치에서 돌릴 수 있습니다.
- 실패 원인은 게임 로그(`Player.log`)보다 로더 로그(`XR_LOADER_DEBUG=all`)에 정확하게 나왔습니다. 다음에는 런타임 문제를 로더 로그부터 확인해야겠습니다.
- 원본이 없어도 IL2CPP 빌드에 BepInEx로 코드를 붙일 수 있다는 것을 알게 됐습니다. 메타데이터에 클래스와 메서드 이름이 남아 있어서, 게임 안의 기능을 그대로 불러 쓸 수 있었습니다.
- 다음 프로젝트에는 처음부터 녹화용 디버그 키(무적, 즉시 시전, 씬 이동)를 넣어 두어야겠습니다.
- 플레이 영상은 기기를 반납하기 전에, 원본은 지우기 전에 남겨 두어야 한다는 것을 깨달았습니다.

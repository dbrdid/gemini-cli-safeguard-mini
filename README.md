# 에이전트 세이프가드 미니 — Google Gemini CLI용 (위험명령 차단 훅)

Google **Gemini CLI**가 `rm -rf`, `git push --force`, `git reset --hard`, `curl | sh` 같이
**되돌릴 수 없는 명령**을 실행하기 **직전**에 막는 가장 작은 훅입니다. Python 표준 라이브러리만 씁니다.

> ⚠️ **왜 필요한가:** 실제로 Gemini CLI가 `mkdir` 실패를 성공으로 착각해 파일을 덮어써 날린 사건(2025.7)이 있었습니다. AI 에이전트는 좋은 의도로도 되돌릴 수 없는 명령을 실행합니다. 프롬프트로 부탁하는 건 안전장치가 아닙니다.

---

## 설치 (3분)

1. `precheck-mini.py`를 원하는 곳에 둡니다. 예: `~/.gemini/precheck-mini.py`
2. `~/.gemini/settings.json`(또는 프로젝트 `.gemini/settings.json`)에 `settings.example.json`을 합칩니다. `command`는 **본인 절대경로로**:
   ```json
   {
     "hooks": {
       "BeforeTool": [
         {
           "matcher": "run_shell_command",
           "hooks": [
             { "type": "command", "command": "python3 /Users/you/.gemini/precheck-mini.py" }
           ]
         }
       ]
     }
   }
   ```
3. Gemini CLI를 다시 시작합니다. (프로젝트 훅이면 신뢰 확인이 뜰 수 있어요 — 승인)

테스트: Gemini에게 `rm -rf ./없는폴더_test`를 시켜보세요. "차단됨" 메시지가 뜨면 정상입니다.

---

## 솔직한 한계 (중요)

- 이 미니는 **정규식 기반 기본 차단**입니다. **따옴표/인코딩/변수조립 우회**(`r''m -rf`, `$'\x72\x6d'`, `x=rm; $x -rf`)는 못 막습니다 — 문자열 검사의 원리적 한계입니다.
- 그래서 **Gemini 내장 샌드박스(`--sandbox`, Docker/Podman/Seatbelt)와 함께** 쓰는 걸 권합니다. 훅이 새는 걸 샌드박스가 받습니다.
- Gemini CLI 버전에 따라 훅 입력/출력 형식이 바뀔 수 있습니다. 안 막히면 `precheck-mini.py`가 받은 입력을 확인해 조정하세요.

## 한 겹 더 — 풀 키트

| | 이 무료 미니 | 풀 키트 |
|---|---|---|
| 위험명령 차단 | 정규식 (우회됨) | **정규화 후 검사**(따옴표·인코딩·경로 우회까지) |
| 작업폴더 밖 보호 | ❌ (내장 샌드박스에 의존) | **OS 샌드박스 묶음 설정** |
| 검증 | ❌ | **적대적 우회 144건 차단·오탐 0**, 재현 스크립트 동봉 |

👉 **풀 키트:** (크몽 링크) · (Gumroad 링크 — 영문)  *(준비중)*

---

## 라이선스
MIT (`LICENSE` 참고). *동작 환경: Google Gemini CLI (BeforeTool 훅 지원 버전). macOS/Linux/WSL.*

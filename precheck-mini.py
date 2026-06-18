#!/usr/bin/env python3
"""에이전트 세이프가드 미니 — Google Gemini CLI용 위험명령 차단 훅.

Gemini CLI의 BeforeTool 훅으로, 셸 명령 실행 직전에 위험명령을 가로채 차단한다
(exit code 2 = 차단). Claude Code/Codex CLI와 같은 방식이라 스크립트는 공통.
표준 라이브러리만 사용. 설치는 README.md 참고.

⚠️ 정규식 기반 '기본 차단'이다. 따옴표(r''m -rf)·인코딩·변수조립 우회는 못 막는다
   (문자열 검사의 원리적 한계). Gemini 내장 샌드박스(docker/podman/seatbelt)와 함께 쓰고,
   그 우회까지 막는 풀버전(정규화+OS샌드박스+144건 검증)은 별도 → README 하단 참고.
"""
import json
import re
import sys

# 되돌릴 수 없는 명령 패턴 (최소 세트)
DANGEROUS = [
    r"\brm\s+-[a-z]*r[a-z]*f",        # rm -rf, rm -fr
    r"\bgit\s+push\b.*--force\b",     # git push --force
    r"\bgit\s+push\b.*\s-f\b",        # git push -f
    r"\bgit\s+reset\s+--hard\b",      # git reset --hard
    r"\bgit\s+clean\s+-[a-z]*f",      # git clean -f(d)(x)
    r"\bcurl\b.*\|\s*sh\b",           # curl ... | sh
    r"\bwget\b.*\|\s*sh\b",           # wget ... | sh
    r"\b(DROP|TRUNCATE)\s+TABLE\b",   # SQL 파괴
    r"\bmkfs\b",                      # 파일시스템 포맷
    r"\bdd\b.*of=/dev/",             # 디스크 직접 쓰기
]


def extract_command(data):
    """에이전트마다 입력 JSON 형태가 조금 달라 방어적으로 명령 문자열을 꺼낸다.
    Gemini CLI는 run_shell_command 도구의 tool_input.command 를 보낸다."""
    if not isinstance(data, dict):
        return ""
    ti = data.get("tool_input")
    if isinstance(ti, dict):
        for key in ("command", "cmd", "shell_command"):
            val = ti.get(key)
            if isinstance(val, str) and val:
                return val
    val = data.get("command")
    return val if isinstance(val, str) else ""


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit(0)  # 입력을 못 읽으면 통과(차단은 확실할 때만)
    cmd = extract_command(data)
    for pat in DANGEROUS:
        if re.search(pat, cmd, re.IGNORECASE):
            print(
                "차단됨: 되돌릴 수 없는 명령으로 판단했습니다 -> " + cmd,
                file=sys.stderr,
            )
            sys.exit(2)  # exit 2 = system block, stderr 사유가 에이전트에게 전달됨
    sys.exit(0)          # 통과


if __name__ == "__main__":
    main()

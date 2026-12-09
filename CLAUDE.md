# bakerydemo 현대화 — Wagtail 8.1 · Django 6 · Python 3.12

레거시 bakerydemo(Wagtail 2.16 · Django 4.0 · Python 3.10)를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 올린 뒤에도 사용자 기능은 그대로여야 한다. 지킬 것은 `notes/request.md`대로다. 올리기를 막는 것과 깨질 위험은 `notes/problems.md`에 있다.

## 폴더

폴더마다 역할과 Claude의 권한이다.

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모: 요청 · 체크리스트 · 분석 · 문제 기록 | 묻지 않고 쓴다 |
| `tests/expected/` | 테스트 기대값 | 고치지 않는다 |
| `requirements/` | 의존성 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 폴더(`manage.py`가 있는 곳)에서 실행한다.

- 앱 Python: `.\.venv\Scripts\python.exe` (Git Bash에서는 `.venv/Scripts/python.exe`)
- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv\Scripts\python.exe manage.py test`

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 고치지 않고 멈춘다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사람이 판단할 것: 정하거나 직접 확인할 것 1~3줄

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

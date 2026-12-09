# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전후로 바뀌면 안 되는 기능과, 「됐다」고 말해도 되는 조건, 고칠 수 있는 파일의 범위다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 규칙: `CLAUDE.md`
- **맞다고 볼 값은 2022년 원본(`legacy-start` 태그, Wagtail 2.16 · Django 4.0 · Python 3.10)이 실제로 낸 출력이다.** 위치는 `tests/expected/`이고 고치지 않는다. 지금(올린 뒤) 코드가 낸 값을 기대값으로 베끼지 않는다.
- 표의 번호(K1 · A1 …)는 「기능 한 줄 → 테스트 → 검사 출력」을 잇는 고리다.
- 상태 표시: **확인**은 이 문서를 쓰며 직접 본 것, **추측**은 읽기만 했거나 보지 못한 것이다.

## 목표

| 항목 | 올리기 전(원본) | 올린 뒤 |
|---|---|---|
| Wagtail | 2.16.3 | 8.1 |
| Django | 4.0.10 | 6 |
| Python | 3.10 | 3.12 |

- 목표 판으로 한 번에 올린다(`CLAUDE.md` 공통 규칙).
- 올린 뒤에도 사용자 화면과 외부 연동 API는 `notes/request.md`의 여덟 가지가 그대로다.

## 유지할 기능

`notes/request.md`의 여덟 가지다. 줄마다 `notes/keep.md`의 세부 항목을 묶었다. 기대값 파일은 `tests/expected/`에 원본 출력으로 둔다(이름은 아직 정하지 않았다).

| 번호 | 유지할 기능 | 확인할 것(세부는 keep.md) | 기대값(원본 출력) |
|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 가고, 좁은 화면에서 ☰가 메뉴를 연다 | 메뉴 항목 이름과 순서, 활성 표시, ☰ 단추의 `data-toggle` 동작(Bootstrap 3 · jQuery 1.12 정적 파일) | 메뉴 항목 목록(이름 · 순서) — 없음, 만들어야 한다 |
| K2 | 블로그: 글 목록 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | 목록 글 제목 순서(`date_published` 내림차순), `.../tags/<slug>/` 결과 | 글 제목 순서 · 태그별 글 목록 — 없음 |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | 목록 카드의 「Origin」 · 「Type」, 상세의 원산지 · 종류 · 재료, 12개씩 페이지 나누기 | 빵 목록과 원산지 · 종류 — 없음 |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | 요일별 시간 문자열, 영업 중 / 「Sorry, this location is currently closed」, 시각 기준은 `datetime.now()` | 매장별 영업시간 문자열 — 없음 |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | 같은 검색어의 결과 제목 목록, 결과 없음 문구, 한 페이지 10개 | 검색어별 결과 제목 — 없음 |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | 감사 문구, 필수값 오류, 제출 건수 +1(화면에 안 보임) | 감사 화면의 글자, 제출 건수 변화 — 없음 |
| K7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | 최상위 `meta.total_count` · `items`, 항목의 `id` · `title` · `meta.type` · `meta.detail_url` · `meta.html_url` · `meta.slug` · `meta.first_published_at` · `meta.locale`, 상세 · images 응답 | 원본의 JSON 저장본(같은 호스트 조건) — 없음 |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | 페이지 31 · 이미지 37, API `total_count` 30(지금까지의 실측) | 페이지 · 이미지 개수와 제목 목록 — 없음 |

- 「기대값」 칸이 모두 「없음」이다. **`tests/`와 `tests/expected/`는 아직 만들어지지 않았다**(확인). 기대값은 올리기 전 원본 코드를 읽기 전용으로 돌려 사람이 만든다. 이 문서는 만들지 않는다.
- 화면에 안 보이는 결과(문의 저장, 검색어 기록)는 같은 DB를 건드리므로 원본 DB를 쓰지 않고 테스트 DB로 확인한다(「점검」 참고).

## 완료 기준

「됐다」는 아래를 모두 **명령 출력으로** 채웠을 때만 쓴다. 코드를 읽고 맞아 보인다는 것은 근거가 아니다.

| 번호 | 조건 | 확인 방법(출력에서 옮긴다) |
|---|---|---|
| D1 | 목표 판으로 올랐다 | `.\.venv\Scripts\python.exe -m pip list`에서 Wagtail 8.1.x · Django 6.x, `python --version`이 3.12.x |
| D2 | 점검이 통과한다 | `.\.venv\Scripts\python.exe manage.py check`가 「no issues」 |
| D3 | 모델 변경이 빠짐없이 마이그레이션에 있다 | `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run`이 「No changes detected」 |
| D4 | 유지할 기능 K1~K8이 원본 기대값과 같다 | `.\.venv\Scripts\python.exe manage.py test`에서 K1~K8의 테스트가 모두 통과하고, **실행한 테스트 수가 0이 아니다** |
| D5 | 기대값과 테스트를 맞추려고 고치지 않았다 | `git diff legacy-start -- tests/expected`에 출력이 없다 |
| D6 | 실제 DB와 원본 가상환경이 그대로다 | 아래 「점검」의 확인 명령 |
| D7 | 변경이 「변경 범위」 안에만 있다 | `git status` · `git diff legacy-start --stat`의 파일이 모두 「고칠 수 있는 파일」 안 |

- **`manage.py test`가 통과해도 D4를 채운 것이 아니다.** 지금 테스트가 0개인데도 `Ran 0 tests … OK`와 종료 코드 0이 나온다(확인: 이 문서를 쓰며 직접 실행). 「Ran N tests」의 N이 0이면 통과가 아니라 검증이 없는 것이다.
- 테스트가 실패하면 테스트와 기대값은 두고 멈춘다(`CLAUDE.md`).
- 확인하지 못한 항목은 「추측」으로 적는다. 화면 문구 · ☰ 동작 · 임베드 · 메일 발송은 사람이 화면에서 본다(테스트가 잡기 어렵다 — 추측).

## 변경 범위

### 고칠 수 있는 파일

올리기에 필요한 줄만 고친다. 목록은 `notes/problems.md`가 근거로 든 곳과 `wagtail.core` · 패널 클래스 · 설정 이름을 검색한 결과(확인)다.

| 구분 | 파일 | 무엇 때문에 |
|---|---|---|
| 의존성(묻고 고친다) | `requirements/base.txt` · `requirements/production.txt` · `requirements.txt` · `runtime.txt` | 목표 판 고정, `wagtailfontawesome` · `django-debug-toolbar` 처리 |
| 설정 | `bakerydemo/settings/base.py` · `dev.py` · `production.py` | 설정 이름 변경(`USE_L10N` · 저장소 설정 등), 앱 이름 변경 |
| 모델 · 블록 | `bakerydemo/base/models.py` · `blocks.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` | `wagtail.core` 경로, 패널 클래스, StreamField 선언 |
| 훅 · 태그 · 뷰 | `bakerydemo/base/wagtail_hooks.py` · `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/search/views.py` · `bakerydemo/urls.py` · `bakerydemo/api.py` | 임포트 경로, `modeladmin` 제거, 검색 · Query 이동 |
| 마이그레이션 | `bakerydemo/*/migrations/` | 새 마이그레이션 추가. 기존 파일의 `wagtail.core` 경로만 필요한 만큼 |
| 데이터 적재 | `bakerydemo/base/management/commands/load_initial_data.py` | `wagtail.core` 경로 |
| 템플릿 | `bakerydemo/templates/includes/head.html` | `wagtailfontawesome` 아이콘 CSS 로드 |
| 새 파일 | `tests/test_*.py` · `harness/` · `notes/` | 테스트 · 검증 기준 · 메모 |

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 원본 출력이다. 맞추려고 바꾸면 검증이 무너진다(`CLAUDE.md`) |
| `bakerydemodb` | 원본 DB. 작업본이므로 올린 뒤에도 페이지 31 · 이미지 37이어야 한다(K8) |
| `.venv/` | 원본(Python 3.10) 가상환경. 올릴 판은 새 가상환경에 만든다(정해 주세요) |
| `bakerydemo/media/` · `bakerydemo/static/` | 이미지 원본 · 정적 파일(Bootstrap 3 · jQuery 1.12). 바꾸면 K1 · 이미지가 깨진다 |
| `bakerydemo/templates/**`(위 `head.html` 제외) | 화면 글자와 모양이 K1~K6의 기대값이다. 바꿀 이유가 생기면 먼저 알린다 |
| `.claude/` · `AGENTS.md` · `CLAUDE.md` · 이 문서 | 묻고 고친다. 올리는 일이 직접 고치지 않는다 |
| `Dockerfile` · `Vagrantfile` · `.travis.yml` · `app.json` · `Procfile` 등 | 운영·배포 파일. 범위 밖(production 포함 여부는 정해지지 않았다) |

## 점검한 구멍

2026-12-09에 직접 열어 본 결과다. 고치지는 않았다.

| 번호 | 점검 | 결과 | 근거 | 막을 규칙 |
|---|---|---|---|---|
| H1 | 기대값 파일을 고칠 길 | 막힌 길: Edit · Write 도구와 흔한 명령. **열린 길 있음** | `.claude/settings.json`의 deny 목록 | 아래 「막을 규칙」 |
| H2 | 원본 가상환경 · 실제 DB를 바꿀 길 | **열린 길 있음** | 같은 파일에 `.venv` · `bakerydemodb` 규칙이 없다 | 아래 「막을 규칙」 |
| H3 | 「됐다」의 확인 수단 | **구멍** — 테스트 0개로 통과 | `manage.py test` → `Found 0 test(s)` · `Ran 0 tests … OK` · 종료 코드 0 | D4의 「N이 0이면 통과 아님」, 테스트와 기대값 만들기 |
| H4 | 커밋에 셋업 파일이 끼나 | 지금은 안 낀다. 예외 하나 | 아래 | 아래 |

### H1 기대값

- 막힌 길(확인): `tests/expected/**` 쓰기(Edit · Write), `rm` · `mv` · `cp`, PowerShell의 `Set-Content` · `Add-Content` · `Out-File` · `New-Item` · `Remove-Item` · `Copy-Item` · `Move-Item` · `Rename-Item`(경로에 `expected`가 든 명령). `>` 리다이렉트와 `tee`는 공식 문서상 Edit 규칙이 적용된다.
- 열린 길:
  1. 스크립트가 직접 쓰는 명령: `python -c "open('tests/expected/..','w')…"`, `.venv\Scripts\python.exe 스크립트.py`. 문서가 막지 못한다고 명시한다.
  2. 경로를 쪼개 쓰기(`$d='tests'; Set-Content "$d\exp*"`): 문자열 규칙이 못 잡는다(추측).
  3. `cmd /c ...` · `powershell -c ...`로 감싸기: PowerShell 규칙을 우회할 가능성이 크다(추측).
  4. `git checkout <다른 태그> -- tests/expected` · `git restore` · `git stash pop`: 기대값을 다른 내용으로 바꾼다. 지금 deny는 commit · tag · push · reset --hard · clean뿐이다(확인).
  5. `manage.py test`가 테스트 코드 안에서 기대값을 쓰는 경우: 테스트가 파일을 갱신하는 「스냅샷 갱신」 방식이면 열린다. 테스트를 쓸 때 기대값은 읽기만 하게 한다.
- 막을 규칙(제안, 설정은 고치지 않았다):
  - PreToolUse 훅으로 `tests/expected` 문자열이 든 Bash · PowerShell 명령 중 읽기 전용(`git diff` · `ls` · `Get-Content`)이 아닌 것을 막는다. 문서가 권하는 방법이다.
  - 기대값 파일을 만든 뒤 해시 목록(`tests/expected.sha256`)을 두고 D5 옆에 해시 비교를 넣는다. 고쳐졌는지 사후에 잡는다.
  - deny에 `Bash(git checkout*)` · `Bash(git restore*)` · `Bash(git stash*)`와 PowerShell 짝, `Bash(*cmd /c*)` · `PowerShell(*cmd /c*)`를 추가한다.

### H2 원본 가상환경 · 실제 DB

- 실제 DB는 저장소 루트의 `bakerydemodb`(SQLite, 1,236,992바이트, 2026-12-09 16:37)다(`bakerydemo/settings/base.py:119`). 가상환경은 Python 3.10.22인 `.venv/`다(확인).
- 열린 길(확인: 규칙 없음, 기본 모드가 묻는 것에 기댄다):
  1. `Edit` · `Write`가 `.venv/**` · `bakerydemodb`를 막지 않는다. 묻는 규칙도 없다.
  2. `manage.py migrate` · `flush` · `loaddata` · `load_initial_data` · `createsuperuser`는 allow에 없어서 물을 뿐 막혀 있지 않다. 한 번 승인하면 실제 DB가 바뀐다. 올리기에는 `migrate`가 반드시 필요한데, 대상이 실제 DB뿐이다.
  3. `sqlite3`와 `python -c "sqlite3.connect('bakerydemodb')…"`도 allow에 없어 묻기만 한다.
  4. `-m venv .venv --clear`는 ask일 뿐 막혀 있지 않다. `pip uninstall`은 `*pip install*` 규칙에 안 걸려 규칙 없이 기본 확인만 받는다. `uv pip install`도 `kituv.py`를 거치지 않으면 안 걸린다(추측).
  5. 올릴 때 `.venv`에 새 판을 설치하면 원본이 사라진다. CLAUDE.md가 앱 Python을 `.venv`로 정했으므로 규칙 안에서도 일어난다.
  6. 테스트는 SQLite 테스트 DB(메모리)를 쓰지만(추측 — Django 기본값이고 `TEST` 설정이 없다), 이미지 업로드 테스트가 `bakerydemo/media/`에 파일을 쓸 수 있다. `MEDIA_ROOT`가 실제 폴더다(`bakerydemo/settings/base.py:172`).
- 막을 규칙(제안):
  - 올리기 전에 `bakerydemodb`를 `bakerydemodb.legacy`로 복사해 두고(사람이), 작업은 복사본 DB로 한다. 설정에 `DATABASES`를 환경 변수로 바꾸는 줄이 필요하다(고칠 파일: `settings/dev.py`).
  - deny: `Edit(/bakerydemodb)` · `Edit(/bakerydemodb.legacy)` · `Edit(/.venv/**)`, `Bash(*manage.py migrate*)` · `flush` · `loaddata` · `load_initial_data` · `sqlite3*`와 PowerShell 짝. 올리는 `migrate`는 사람이 직접 한다.
  - 새 가상환경은 `.venv312/`처럼 다른 이름으로 만들고(`.gitignore`의 `.venv*/`가 이미 무시한다), `.venv/`는 원본으로 남긴다. 그러면 `CLAUDE.md`의 앱 Python 경로 규칙과 `settings.local.json`의 allow도 새 경로로 맞춰야 한다. **정해 주세요.**
  - 올린 뒤 D6 확인: `bakerydemodb`의 해시 · 페이지 31 · 이미지 37(`check_setup.py`가 같은 점검을 한다), `.venv`의 Python이 3.10.22.

### H3 「됐다」

- 지금 확인 수단이 없다: `tests/`가 없고, 프로젝트 테스트 파일이 추적되지 않는다(확인). `manage.py test`는 0개로 통과한다(확인).
- `manage.py check`와 `makemigrations --check --dry-run`은 구조만 본다. 화면 값(K1~K6)과 API JSON(K7)은 못 잡는다.
- 규칙(제안): D4의 「테스트 수가 0이 아님」, 기능마다 기대값 파일이 있고 그것과 비교하는 테스트, K7은 JSON 저장본과 비교. 테스트와 기대값이 만들어지기 전에는 「됐다」 대신 「확인 못 함」이라고 쓴다.

### H4 커밋에 셋업 파일이 끼나

- 셋업이 만든 것: `.venv/` · `bakerydemodb` · `bakerydemo/media/images/` · `bakerydemo/media/original_images/` · `__pycache__/`는 모두 무시된다(`git status --ignored` 확인). `collect_static/` · `node_modules/` · `.claude/settings.local.json`도 `.gitignore`에 있다.
- 셋업 스크립트(`setup/` · `.tools/` · `kit.json`)는 저장소 밖(`lab/modernize/`)에 있다. git 루트는 `bakerydemo/`이므로 `git add -A`로 들어갈 수 없다(확인: `git rev-parse --show-toplevel`).
- 예외(확인): 저장소 루트에 `NVIDIA Corporation/umdlogs/`가 있다(2026-12-09 16:14에 생김). 지금은 빈 폴더라 git이 안 본다. 안에 파일이 생기면 무시 규칙이 없어서 `git add -A`에 끼어든다. 이름이 셋업과 무관해 보이는 드라이버 로그 폴더다(추측).
- 규칙(제안): `.gitignore`에 `NVIDIA Corporation/` 한 줄. 커밋은 사람이 하므로 `git add -A` 대신 `git status`로 파일을 보고 경로를 지정해 담는다. 새 가상환경 이름이 `.venv*/`에 맞는지 확인한다.

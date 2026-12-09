# 문제 기록 (초안) — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

작성일: 2026-12-09. 이 문서는 초안이다. 어떤 문제를 올릴지는 아래 「고르기 표」에서 직접 고른다. 코드는 고치지 않았다.

- 참고: `notes/request.md`(요청), `notes/gap.md`(차이 분석), `notes/keep.md`(지킬 기능 체크리스트)
- 문제로 올린 기준: **올리기를 막는 줄**, 또는 **`keep.md`의 기능을 깨뜨릴 수 있는 줄**만 올렸다. 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 수준: **확인** = 공식 문서나 코드에서 직접 본 것, **추측** = 직접 확인하지 못한 것(`gap.md`와 같은 표기)
- 범위: **필수** = 사용자 기능과 개발 환경에 직접 걸리는 것, **운영** = 운영 배포 설정(`production.*`, Dockerfile 등)에만 걸리는 것. `gap.md`의 결정 대기 3번(운영 범위를 넣을지)이 정해지지 않아서 운영 문제는 따로 표시했다.
- 경로 줄임: `T/` = `bakerydemo/templates/`
- 「직접 확인 방법」의 명령은 PowerShell 기준이며, 올린 환경의 Python으로 실행한다.

## 고르기 표

올릴 문제에 `[x]`를 표시한다.

| 올림 | ID | 제목 | 구분 | 성격 | 범위 | 묶음 |
|---|---|---|---|---|---|---|
| [ ] | P01 | 요구 판 범위 충돌(Django, Wagtail) | 패키지 | 막음 | 필수 | G1, G2 |
| [ ] | P02 | `wagtailfontawesome`가 새 Wagtail에서 안 뜸 | 패키지 | 막음 | 필수 | G1, G3 |
| [ ] | P03 | `django-debug-toolbar` 범위 | 패키지 | 막음 | 필수 | G1 |
| [ ] | P04 | `wagtail.core` 경로 제거 | 코드 | 막음 | 필수 | G2 |
| [ ] | P05 | 패널 클래스와 `edit_handlers` 제거 | 코드 | 막음 | 필수 | G2 |
| [ ] | P06 | `modeladmin` 제거 | 코드 | 막음 | 필수 | G2 |
| [ ] | P07 | StreamField 본문 JSON 변환 | 데이터 | 깨짐 | 필수 | G2, G4 |
| [ ] | P08 | `Query` 이동(검색 기록) | 코드 | 깨짐 | 필수 | G2, G5 |
| [ ] | P09 | 검색 결과 일치·인덱스 | 코드 | 깨짐 | 필수 | G5 |
| [ ] | P10 | API 응답의 이름·값 동일성 | 코드 | 깨짐 | 필수 | G2, G4 |
| [ ] | P11 | 문의 제출 저장·메일 | 데이터 | 깨짐 | 필수 | G4 |
| [ ] | P12 | 날짜·시간 표기 문자열 | 템플릿 | 깨짐 | 필수 | G1 |
| [ ] | P13 | 블로그 태그 라이브러리 승격 | 데이터 | 깨짐 | 필수 | G4 |
| [ ] | P14 | Python 3.9/3.10 고정 | 패키지 | 막음 | 운영 | G6 |
| [ ] | P15 | 운영 전용 패키지 고정판 | 패키지 | 막음 | 운영 | G6 |
| [ ] | P16 | Elasticsearch 5 백엔드 | 코드 | 막음 | 운영 | G5, G6 |
| [ ] | P17 | 정적·미디어 스토리지 설정 제거 | 코드 | 막음 | 운영 | G6 |

## 얽힌 묶음

함께 풀어야 하는 문제들이다. 한쪽만 풀면 다른 쪽에서 다시 막히거나 확인이 안 된다.

- **G1. `requirements/base.txt` 한 파일 안의 판 범위(P01, P02, P03, P12):** 세 줄(`Django`, `wagtail`, `wagtailfontawesome`, `django-debug-toolbar`)이 한 번의 설치 계산에서 같이 풀려야 한다. 하나라도 범위가 맞지 않으면 설치가 실패한다. P12는 Django를 올릴 때(`USE_L10N` 제거 등) 같이 나온다.
- **G2. Wagtail 단계 올리기(P01, P04, P05, P06, P07, P08, P10):** 문서는 한 번에 한 feature 릴리스씩 올리라고 한다(`gap.md` 「먼저 알아둘 사실」). 제거 시점이 단계마다 다르다(5.0: `wagtail.core`, 패널 클래스 제거, JSON 필드 필수, 6.0: `modeladmin` 제거, `Query` 이동 완료). 그래서 이 문제들은 순서를 정해 같이 풀어야 한다.
- **G3. 아이콘(P02):** 패키지 문제(P02)와 `T/includes/head.html:30-31`의 템플릿 한 줄이 같이 바뀐다. 푸터와 빵부스러기 아이콘에 영향이 있다.
- **G4. 데이터 변환(P07, P10, P11, P13):** 본문 JSON 변환(P07)과 문의 제출 JSON 변환(P11)과 태그 마이그레이션(P13)이 같은 DB(`bakerydemo`의 sqlite 파일)에서 이어서 돈다. 앞 단계 결과가 틀리면 API 응답(P10)도 틀어진다. 올리기 전에 DB 복사본을 만들어 두고, 변환마다 같은 확인 방법으로 비교해야 한다.
- **G5. 검색(P08, P09, P16):** `Query`를 옮기는 문제(P08)와 검색 엔진 이관 문제(P09)가 같은 화면(`/search/`)을 건드린다. 운영 Elasticsearch(P16)는 같은 설정(`WAGTAILSEARCH_BACKENDS`)의 다른 값이다.
- **G6. 운영 묶음(P14, P15, P16, P17):** 모두 운영 범위 결정을 따른다. 운영을 이번에 안 올리면 넷 다 건너뛸 수 있다.

---

## P01. 요구 판 범위 충돌(Django, Wagtail)

- **구분 / 성격 / 범위:** 패키지 / 막음 / 필수
- **영향 기능:** 전체(앱이 설치되지 않는다)
- **문제:** `requirements/base.txt:1`의 `Django>=4.0,<4.1`과 `:3`의 `wagtail>=2.16,<2.17`이 목표 버전과 충돌한다.
- **근거:** Wagtail 8.1은 `Django>=5.2`(문서 표는 5.2, 6.0, 6.1), `Python>=3.11`을 요구한다(PyPI wagtail/8.1, `upgrading.html` 지원 표). Django 6.0은 Python 3.12 이상이다(Django 6.0 릴리스 노트). `gap.md` 표 1행. 수준: **확인**
- **완료 상태:** `requirements/base.txt`의 `Django`와 `wagtail` 줄이 Wagtail 8.1이 받는 범위(Django 5.2~6.1)가 되고, 새 환경에서 `pip install -r requirements/base.txt`가 충돌 없이 끝난다.
- **직접 확인 방법:**
  1. 올린 환경에서 `py -3.12 ..\setup\kituv.py pip list -p .venv`로 `django`가 6.0 이상(또는 5.2 이상), `wagtail`이 8.1.x인지 본다.
  2. `.\.venv\Scripts\python.exe manage.py check`가 오류 없이 끝난다.
- **얽힘:** G1, G2. Wagtail은 한 단계씩 올리는 것이 문서의 권고라서, 최종 범위만 고치는 것으로 끝나지 않는다.

## P02. `wagtailfontawesome`가 새 Wagtail에서 안 뜸

- **구분 / 성격 / 범위:** 패키지 / 막음 / 필수
- **영향 기능:** 전체(관리자 시작 실패), 푸터 SNS와 빵부스러기 홈 아이콘(`keep.md` §1)
- **문제:** `requirements/base.txt:4`의 `wagtailfontawesome<1.2`. 설치된 1.1.4의 `wagtail_hooks.py:2`가 `pkg_resources`를, `:10-14`가 `wagtail.core.hooks`를 가져온다. 이 모듈은 5.0에서 제거되고 대체 임포트도 없어서 시작이 실패한다. 같은 패키지의 `templatetags/wagtailfontawesome.py:13`은 `format_html(mark_safe(...))`를 인자 없이 호출한다(Django 6에서 거부될 가능성).
- **근거:** `gap.md` 표 3~4행. 최신 1.2.1은 2020-01-20 릴리스로 Wagtail 8 지원 선언이 없다. 대체 후보 `wagtail-font-awesome-svg` 2.0은 Wagtail 5~7만 분류자에 있다. 수준: 설치된 1.1.4의 코드는 **확인**, 1.2.1과 대체 후보의 동작, Django의 인자 없는 `format_html` 제거는 **추측**
- **완료 상태:** 새 환경에서 관리자와 사이트가 뜨고, 푸터 SNS 아이콘과 빵부스러기 홈 아이콘이 이전처럼 보인다(패키지 교체든 CSS 직접 포함이든 방식은 정하지 않았다).
- **직접 확인 방법:**
  1. `.\.venv\Scripts\python.exe manage.py runserver 8040` 후 `http://127.0.0.1:8040/` 하단 푸터에 아이콘 3개가 보인다.
  2. 아무 하위 페이지(예: 빵 상세)에서 빵부스러기 맨 앞에 홈 아이콘이 보인다.
  3. `http://127.0.0.1:8040/admin/` 로그인 화면이 열린다.
- **얽힘:** G1(요구 범위와 같이 풀림), G3(`T/includes/head.html:30-31`의 `{% fontawesome_css %}` 한 줄).

## P03. `django-debug-toolbar` 범위

- **구분 / 성격 / 범위:** 패키지 / 막음 / 필수
- **영향 기능:** 전체(`urls.py`가 무조건 임포트)
- **문제:** `requirements/base.txt:5`의 `django-debug-toolbar<4`. 최신 9.0.0은 `django>=5.2`이고 분류자에 Django 5.2, 6.0, 6.1이 있다. 3.x가 Django 6에서 도는지는 선언이 없다. `urls.py:5`, `:21`이 `debug_toolbar`를 무조건 임포트하므로 패키지가 빠지거나 맞지 않으면 시작이 막힌다.
- **근거:** `gap.md` 표 5행. 수준: 최신은 **확인**, 3.x 동작은 **추측**
- **완료 상태:** 새 환경에서 `manage.py check`가 통과하고 `urls.py`의 임포트 오류가 없다.
- **직접 확인 방법:** `.\.venv\Scripts\python.exe manage.py check`가 통과하고, `.\.venv\Scripts\python.exe -c "import debug_toolbar"`가 오류 없이 끝난다.
- **얽힘:** G1.

## P04. `wagtail.core` 경로 제거

- **구분 / 성격 / 범위:** 코드 / 막음 / 필수
- **영향 기능:** 전체. 특히 메뉴(`navigation_tags.py:3`), 검색(`search/views.py:5`), 사이트 라우팅(`urls.py:9`)
- **문제:** 앱 코드 9개 파일 14줄이 `wagtail.core.*`를 임포트한다(`base/blocks.py:3`, `base/models.py:16-17`, `base/templatetags/navigation_tags.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`, `:11`, `search/views.py:5`, `urls.py:9`, `base/management/commands/load_initial_data.py:8`). `settings/base.py:60`의 앱 이름 `'wagtail.core'`도 같다. 마이그레이션 8개 파일도 `wagtail.core.blocks`, `wagtail.core.fields`를 쓴다. 이 모듈은 Wagtail 5.0에서 제거됐다.
- **근거:** `gap.md` 표 10행. 새 경로는 `wagtail.models`, `wagtail.fields`, `wagtail.blocks`, `from wagtail import urls`(현행 문서 예시). `wagtail updatemodulepaths`가 마이그레이션 파일까지 고치는지는 문서에서 확인하지 못했다. 수준: **확인**(제거와 새 경로), 마이그레이션 자동 변환은 **추측**
- **완료 상태:** `wagtail.core` 문자열이 저장소의 앱 코드, 설정, 마이그레이션 어디에도 남아 있지 않고, 앱이 임포트 오류 없이 뜬다.
- **직접 확인 방법:**
  1. `git grep -n "wagtail\.core" -- bakerydemo` 결과가 0줄이다.
  2. `.\.venv\Scripts\python.exe manage.py check`와 `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run`이 오류 없이 끝난다.
  3. `http://127.0.0.1:8040/`에서 상단 메뉴가 이전과 같은 항목과 순서로 나온다.
- **얽힘:** G2. P02의 패키지도 같은 모듈을 쓴다. `settings/base.py`의 `simple_translation`(`:59`)과 `locales`(`:52`) 앱 이름도 같이 점검한다(`gap.md` 표 14행, 추측).

## P05. 패널 클래스와 `edit_handlers` 제거

- **구분 / 성격 / 범위:** 코드 / 막음 / 필수
- **영향 기능:** 전체(앱이 안 뜸), 관리자 편집 화면
- **문제:** `StreamFieldPanel`(7곳), `ImageChooserPanel`(12곳), `SnippetChooserPanel`(`blog/models.py:38`)과 이 클래스들이 있는 모듈 `wagtail.admin.edit_handlers`, `wagtail.images.edit_handlers`, `wagtail.snippets.edit_handlers`가 5.0에서 제거됐다. 모델 4개 파일(`base/models.py:8-19`, `blog/models.py:13-18`, `breads/models.py:7-14`, `locations/models.py:10-13`)이 시작할 때 임포트 오류를 낸다. `PageChooserPanel`(`base/models.py:257`, `:269`, `:273`, `:277`)은 3.0에서 조건부로만 필요해졌다.
- **근거:** `gap.md` 표 11행. 수준: **확인**
- **완료 상태:** 위 4개 파일이 제거된 모듈과 클래스를 더 이상 가져오지 않고, 관리자에서 각 페이지 유형(홈, 블로그, 빵, 매장, 문의)의 편집 화면이 열린다.
- **직접 확인 방법:**
  1. `git grep -nE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- bakerydemo` 결과가 0줄이다.
  2. `http://127.0.0.1:8040/admin/pages/`에서 각 유형의 페이지 하나씩 편집 화면을 열어 본다.
- **얽힘:** G2. `classname="full"`(13곳) 등 관리자 배치는 이 문제와 같이 손대게 되지만 `keep.md` 범위 밖이라 「올리지 않은 줄」에 있다.

## P06. `modeladmin` 제거

- **구분 / 성격 / 범위:** 코드 / 막음 / 필수
- **영향 기능:** 관리자 화면(빵 분류, 사람, 푸터 문구 관리). 푸터 문구(`keep.md` §1)는 이 관리 화면으로 입력된다.
- **문제:** `base/wagtail_hooks.py:1-2`, `:71-72`의 `wagtail.contrib.modeladmin`(Country, BreadType, BreadIngredient, People, FooterText의 5개 관리 화면)은 Wagtail 6.0에서 제거됐다. `settings/base.py:57`에도 앱이 등록돼 있어서 앱 시작이 막힌다. 같은 모델은 이미 `@register_snippet`으로도 등록돼 있다.
- **근거:** `gap.md` 표 13행. 대체는 `SnippetViewSet`이다. 수준: **확인**
- **완료 상태:** `modeladmin` 문자열이 코드와 설정에 없고, 관리자에서 Country, BreadType, BreadIngredient, People, FooterText를 보고 수정할 수 있다.
- **직접 확인 방법:**
  1. `git grep -n "modeladmin" -- bakerydemo` 결과가 0줄이다.
  2. `http://127.0.0.1:8040/admin/`에서 위 5개 모델이 메뉴나 스니펫에 보인다. `FooterText`를 수정하면 사이트 푸터 문구가 바뀐다.
- **얽힘:** G2(6.0에서 제거).

## P07. StreamField 본문 JSON 변환

- **구분 / 성격 / 범위:** 데이터 / 깨짐 / 필수
- **영향 기능:** 모든 본문과 블록 5종(`keep.md` §3, §4, §5, §8, §9)
- **문제:** 본문 컬럼 6개 테이블이 모두 TEXT다(`base_standardpage`, `base_homepage`, `blog_blogpage`, `breads_breadpage`, `locations_locationpage`, `base_formpage`, DB 실측). 코드는 StreamField 정의 7곳이 모두 `use_json_field`가 없다(`base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`). Wagtail 5.0에서 `use_json_field=True`가 필수가 되고 마이그레이션이 필요하다. 6.0에서는 이 인자를 빼도 된다.
- **근거:** `gap.md` 표 25행(데이터 깨짐). 수준: **확인**
- **완료 상태:** 변환 뒤에도 페이지 31개의 본문이 변환 전과 같은 블록(소제목, 문단, 이미지, 인용문, 임베드)으로 렌더링되고, 마이그레이션이 오류 없이 끝난다.
- **직접 확인 방법:**
  1. 올리기 전에 `bakerydemodb`를 복사해 둔다(예: `Copy-Item bakerydemodb bakerydemodb.before`).
  2. 올리기 전에 홈, 블로그 글 2개, 빵 상세 2개, 매장 상세 1개의 HTML을 저장한다(`Invoke-WebRequest http://127.0.0.1:8040/<경로> -OutFile before-<이름>.html`).
  3. 올린 뒤 같은 주소를 저장해 `Compare-Object (Get-Content before-<이름>.html) (Get-Content after-<이름>.html)`로 본문 영역의 차이를 본다. 날짜, 렌디션 주소 같은 문서 외 차이는 걸러서 읽는다.
- **얽힘:** G2(5.0), G4(문의 JSON, 태그 마이그레이션과 같은 DB에서 이어서 돈다).

## P08. `Query` 이동(검색 기록)

- **구분 / 성격 / 범위:** 코드 / 깨짐 / 필수
- **영향 기능:** 검색(`keep.md` §6), 검색 기록 저장(`keep.md` §10)
- **문제:** `search/views.py:6`의 `from wagtail.search.models import Query`는 6.0에서 `wagtail.contrib.search_promotions`로 이동했다. 이 앱은 `settings/base.py:44`에 이미 등록돼 있다. 현행 문서에서 새 임포트 경로와 `Query.get`, `add_hit`의 유지 여부는 확인하지 못했다. 기록되는 건수는 DB에서 검색어 3건이다.
- **근거:** `gap.md` 표 14행. 수준: 이동은 **확인**, 8.1에서의 경로와 메서드는 **추측**
- **완료 상태:** 검색을 해도 오류가 없고, 같은 검색어를 검색하면 검색어 기록과 조회수가 쌓인다.
- **직접 확인 방법:**
  1. `http://127.0.0.1:8040/search/?q=bread`가 오류 없이 열린다.
  2. 검색 전후의 검색어 기록 건수와 조회수를 비교한다(관리자 「검색어 리포트」나 DB의 `wagtailsearch_query`, `wagtailsearch_querydailyhits` 테이블).
- **얽힘:** G2, G5.

## P09. 검색 결과 일치·인덱스

- **구분 / 성격 / 범위:** 코드 / 깨짐 / 필수
- **영향 기능:** 검색 결과(맞는 글, 빵, 매장이 나온다, `keep.md` §6)
- **문제:** 검색 본체가 7.2부터 외부 `ModelSearch` 라이브러리로 옮겨졌다. `index.SearchField`, `index.Indexed`, `wagtail.search.backends.database`는 현행 문서에 있다. `Page.objects.live().search()`의 `.live()` 조합은 문서에서 확인하지 못했다. 5.0에서 검색 일치 방식이 바뀌었고 6.0에서 `partial_match`가 제거됐다. `search/views.py`가 모델 세 개(`BlogPage`, `BreadPage`, `LocationPage`)에 직접 `.search()`를 건다. 인덱스를 다시 만들어야 할 수 있다(`load_initial_data.py:42`는 `update_index`를 실행한다).
- **근거:** `gap.md` 표 15행. 수준: 임포트는 **확인**, 결과 일치는 **추측**
- **완료 상태:** 올리기 전에 기록해 둔 검색어들의 결과 목록(글, 빵, 매장 항목과 개수)이 올린 뒤에도 같다.
- **직접 확인 방법:**
  1. 올리기 전에 `bread`, `chocolate`, `london`, `blog` 같은 검색어 4개의 결과 제목 목록을 저장한다(`http://127.0.0.1:8040/search/?q=<검색어>`).
  2. 올린 뒤 같은 4개를 비교하고, 목록이 다르면 `.\.venv\Scripts\python.exe manage.py update_index`를 실행한 뒤 다시 비교한다.
- **얽힘:** G5.

## P10. API 응답의 이름·값 동일성

- **구분 / 성격 / 범위:** 코드 / 깨짐 / 필수
- **영향 기능:** 외부 연동 API 전체(`keep.md` §B)
- **문제:** `api.py:12-14`의 세 엔드포인트 클래스 경로는 현행 문서에 그대로 있다. 8.1에서도 지원되지만 8.2부터 폐지 경고, 9.0에서 제거가 예고됐다. 현재 응답(실측)은 `meta.locale`이 목록과 상세에 있고, 상세에는 `show_in_menus`, `seo_title`, `search_description`, `alias_of`, `parent`가 있다. 8.1 문서의 기본 필드 목록에는 `alias_of`가 없다. `settings/base.py:189`의 `WAGTAIL_I18N_ENABLED = True`가 `meta.locale`의 원인으로 보인다.
- **근거:** `gap.md` 표 29행. 수준: 경로는 **확인**, 응답 동일성은 **추측**
- **완료 상태:** 올리기 전에 저장해 둔 `/api/v2/pages/`, `/api/v2/pages/<id>/`, `/api/v2/images/`, `/api/v2/documents/` 응답의 항목 이름과 값이 올린 뒤에도 같다(호스트 이름처럼 환경에 따라 달라지는 값은 같은 조건에서 비교).
- **직접 확인 방법:**
  1. 올리기 전에 `Invoke-RestMethod http://127.0.0.1:8040/api/v2/pages/?limit=20 | ConvertTo-Json -Depth 8 | Set-Content api-pages-before.json`처럼 4개 주소를 저장한다.
  2. 올린 뒤 같은 명령으로 저장하고 `Compare-Object (Get-Content api-pages-before.json) (Get-Content api-pages-after.json)`로 이름과 값을 비교한다. 목록은 앞 20개만 보았으므로 `?type=blog.BlogPage` 같은 유형별 요청도 하나씩 저장한다.
- **얽힘:** G2, G4(본문과 페이지 데이터가 틀어지면 응답도 틀어진다).

## P11. 문의 제출 저장·메일

- **구분 / 성격 / 범위:** 데이터 / 깨짐 / 필수
- **영향 기능:** 문의(`keep.md` §7), 문의 저장과 메일(`keep.md` §10)
- **문제:** `base/models.py:342`의 `AbstractEmailForm`은 3.0에서 보내는/받는 주소 검증이 생기고 제출 데이터(`form_data`)가 JSON 필드가 된다. DB의 제출 1건은 현재 TEXT다. 6.0 이후 Django `send_mail` 위치 인자는 경고를 낸다. 이 프로젝트가 직접 호출하는 곳은 없다(검색 0건).
- **근거:** `gap.md` 표 19행(문의 폼), 26행(DB 현황). 수준: 변경은 **확인**, 영향은 **추측**
- **완료 상태:** 문의를 보내면 감사 화면이 뜨고, 관리자 Forms 화면의 제출 건수가 1 늘며, 받는 주소가 설정된 폼은 메일이 나간다(개발 환경은 콘솔 출력). 기존 제출 1건의 내용이 그대로 보인다.
- **직접 확인 방법:**
  1. 올리기 전에 관리자 Forms 화면에서 기존 제출 1건의 내용을 적어 둔다.
  2. 올린 뒤 같은 제출이 그대로 보이는지 확인한다.
  3. 문의 페이지에서 폼을 보내 감사 화면을 확인하고, 서버를 실행한 터미널에 메일이 출력되는지 본다. 필수값을 비워 보내서 오류 문구가 필드별로 나오는지도 본다. 이 확인은 DB에 제출이 하나 추가되므로 DB 복사본에서 한다.
- **얽힘:** G4(본문 변환과 같은 DB에서 이어서 돈다).

## P12. 날짜·시간 표기 문자열

- **구분 / 성격 / 범위:** 템플릿 / 깨짐 / 필수
- **영향 기능:** 매장 영업시간 표기(`keep.md` §5), 블로그 날짜(`keep.md` §3)
- **문제:** 영업시간(`T/locations/location_page.html:52`, `:55`), 블로그 날짜(`T/blog/blog_page.html:28`, `T/blog/blog_index_page.html:39`)는 로케일 서식으로 출력된다. `settings/base.py:152`의 `USE_L10N = True`는 Django 5.0에서 설정이 제거됐다. 제거 뒤 날짜와 시간 서식이 어떻게 나오는지는 릴리스 노트에 설명이 없다.
- **근거:** `gap.md` 표 17행(`USE_L10N`)과 21행(날짜·시간 표시). 수준: 설정 제거는 **확인**, 문자열 변화는 **추측**
- **완료 상태:** 같은 매장의 같은 요일 영업시간 문자열과 같은 글의 발행일 문자열이 올리기 전과 글자까지 같다.
- **직접 확인 방법:**
  1. 올리기 전에 매장 상세 3곳의 영업시간 줄과 블로그 글 3개의 발행일 문자열을 화면에서 그대로 옮겨 적는다.
  2. 올린 뒤 같은 곳을 비교한다.
- **얽힘:** G1(Django 올리기와 같이 나온다).

## P13. 블로그 태그 라이브러리 승격

- **구분 / 성격 / 범위:** 데이터 / 깨짐 / 필수
- **영향 기능:** 블로그 태그 필터와 태그 목록(`keep.md` §3)
- **문제:** `django-taggit` 2.1.0이 `>=5.0`, `django-modelcluster` 5.3이 `>=6.5`(Wagtail 8.1 요구)로 오르면서 마이그레이션이 같이 돈다. 태그 URL은 `blog/models.py:110`에서 `tag.slug`로 직접 조립하므로 슬러그나 모델이 바뀌면 깨질 수 있다. DB의 태그는 13건(픽스처 기준)이다.
- **근거:** `gap.md` 표 28행(태그). 수준: **추측**
- **완료 상태:** 블로그 목록의 태그 목록과 각 태그를 누른 결과 글 목록이 올리기 전과 같다.
- **직접 확인 방법:**
  1. 올리기 전에 블로그 목록 상단의 태그 이름들과, 태그 2개를 눌러 나오는 글 제목 목록을 적어 둔다.
  2. 올린 뒤 같은 태그를 눌러 비교하고, 없는 태그 주소(`<블로그>/tags/없는태그/`)가 안내 메시지와 함께 목록으로 되돌아가는지도 본다.
- **얽힘:** G4.

## P14. Python 3.9/3.10 고정 (운영)

- **구분 / 성격 / 범위:** 패키지 / 막음 / 운영
- **영향 기능:** 배포(전체)
- **문제:** `runtime.txt:1`은 Python 3.10.2, `Dockerfile:1`, `:33`은 Python 3.9다. Wagtail 8.1은 3.11 이상, Django 6.0은 3.12 이상이 필요하다. 개발용 키트 Python 3.12.10은 이미 있다.
- **근거:** `gap.md` 표 2행. Dockerfile이 쓰는 `libpcre3`, `mime-support` 패키지가 새 Debian 이미지에 남아 있는지는 확인하지 못했다(추측). 수준: 요구 범위는 **확인**
- **완료 상태:** `runtime.txt`와 `Dockerfile`이 Python 3.12를 가리키고, 이미지 빌드가 끝난다.
- **직접 확인 방법:** `docker build .`가 끝나고 `docker run --rm <이미지> /venv/bin/python -V`가 3.12.x를 출력한다.
- **얽힘:** G6.

## P15. 운영 전용 패키지 고정판 (운영)

- **구분 / 성격 / 범위:** 패키지 / 막음 / 운영
- **영향 기능:** 운영 배포 전체
- **문제:** `requirements/production.txt`의 `whitenoise<5.1`(:7), `boto3==1.9.189`(:8), `botocore<1.13`(:12), `django-storages<1.9`(:10), `django-redis==5.2.0`(:15), `dj-database-url==0.4.1`(:4), `django_cache_url==2.0.0`(:15), `google-cloud-storage==1.20.0`(:9)는 2016~2021년 판이다. 최신판의 Django 6.0 지원 표시는 `whitenoise 6.12`, `django-redis 7.0`, `dj-database-url 3.1.2`, `django_cache_url 3.4.6`에서만 확인했다. `django-storages 1.14.6`은 6.0 표시가 없다. 또 `uwsgi`(:5)는 PyPI 2.0.31에 소스 배포 파일 하나뿐이고 Windows 휠이 없어서 이 PC에서는 `requirements.txt` 전체 설치가 안 될 것이다.
- **근거:** `gap.md` 표 7~8행. 수준: 최신판의 표시와 휠 없음은 **확인**, 고정판이 3.12/Django 6에서 동작하는지와 Windows에서의 결과는 **추측**
- **완료 상태:** 새 환경에서 `requirements/production.txt`가 설치되고(Linux 이미지 기준), 운영 설정으로 `manage.py check --deploy`가 통과한다.
- **직접 확인 방법:** Docker 이미지에서 `pip install -r requirements/production.txt`가 끝나고, `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production DJANGO_DEBUG=off /venv/bin/python manage.py check --deploy`가 끝난다.
- **얽힘:** G6.

## P16. Elasticsearch 5 백엔드 (운영)

- **구분 / 성격 / 범위:** 코드 / 막음 / 운영
- **영향 기능:** 운영 검색(`keep.md` §6의 Elasticsearch 갈래)
- **문제:** `requirements/production.txt:2`의 `elasticsearch==5.5.3`과 `settings/production.py:54`의 `wagtail.search.backends.elasticsearch5`. 현행 백엔드는 `elasticsearch7/8/9`와 `opensearch2/3`뿐이고 클라이언트는 서버의 메이저 버전과 같아야 한다(`elasticsearch>=7`). 5.x와 6.x 백엔드는 6.0에서 제거됐다. 또 `WAGTAILSEARCH_BACKENDS`의 `INDEX` 옵션은 7.2에서 `INDEX_PREFIX`로 바뀌었고 8.0에서 제거됐다.
- **근거:** `gap.md` 표 6행, 15행. `INDEX`→`INDEX_PREFIX` 변경은 7.2, 8.0 릴리스 노트에서 확인했다. 수준: **확인**
- **완료 상태:** 운영 설정이 현행 지원 백엔드 하나(예: `elasticsearch8`)와 그에 맞는 클라이언트를 쓰고, 그 서버에 대해 `update_index`와 검색이 된다.
- **직접 확인 방법:** 대상 Elasticsearch 서버를 띄워 두고 운영 설정으로 `manage.py update_index`가 끝나고 `/search/?q=bread`가 결과를 낸다. 서버를 띄울 수 없으면 확인 못 한 것으로 둔다.
- **얽힘:** G5(검색), G6.

## P17. 정적·미디어 스토리지 설정 제거 (운영)

- **구분 / 성격 / 범위:** 코드 / 막음 / 운영
- **영향 기능:** 운영 이미지 표시와 정적 파일
- **문제:** `settings/production.py:92`의 `STATICFILES_STORAGE`, `:101`, `:110`의 `DEFAULT_FILE_STORAGE`는 Django 5.1에서 제거됐다. 대체는 `STORAGES`다. 정적 파일 매니페스트와 S3/GCS 미디어 설정이 무시될 수 있다.
- **근거:** `gap.md` 표 17행. 수준: 제거는 **확인**, 무시된 뒤의 동작은 **추측**
- **완료 상태:** 운영 설정이 `STORAGES`로 정적 파일과 기본 스토리지를 지정하고, `collectstatic`이 끝나며 이미지가 운영 환경에서 보인다.
- **직접 확인 방법:** `git grep -nE "STATICFILES_STORAGE|DEFAULT_FILE_STORAGE" -- bakerydemo`가 0줄이고, 운영 설정으로 `manage.py collectstatic --noinput`이 끝난다.
- **얽힘:** G6.

---

## 올리지 않은 줄

`gap.md` 표의 줄 중에서 문제로 올리지 않은 것과 이유다.

- **하위 의존성이 크게 오른다(`modelcluster`, `taggit`, `DRF`, `django-filter` 등, 새 `django-tasks` 등):** 개별 문제가 아니라 P01~P03을 풀면 설치 계산이 같이 맞춘다. 키트 `lock-2022.txt` 재생성은 작업이지 문제가 아니다(추측).
- **`classname="full"` 13곳:** 4.0에서 지원이 제거되지만 관리자 입력 화면의 배치만 달라지고 `keep.md` 범위 밖이다.
- **`classname="col6"`, `collapsible collapsed`:** 문서에서 확인하지 못했고(추측), 같은 이유로 관리자 배치다.
- **`simple_translation`, `locales` 앱 이름과 `BASE_URL`(`settings/dev.py:8`):** 막는다는 근거가 없다(앱 이름은 추측). `BASE_URL`은 관리자 알림 메일 링크에만 쓰인다. P04의 `manage.py check`에서 드러나면 그때 올린다.
- **`datetime.now()`(`locations/models.py:186`) 영업 상태:** 릴리스 노트에서 연관된 변경을 찾지 못했다(추측). `keep.md` §5의 확인 방법으로 올린 뒤 비교하면 된다.
- **이미지 화질과 포맷 기본값(`WAGTAILIMAGES_JPEG_QUALITY` 85→76, WebP/AVIF를 PNG로 안 바꿈):** `keep.md`가 지키는 것은 이미지 크기와 표시이고 화질은 아니다. 설정 한 줄로 이전 값을 지정할 수 있어서 필요해지면 올린다. 현재 DB의 렌디션은 28개다.
- **문의 폼 HTML 변화(`aria-invalid` 등, `T/base/form_page.html:37-48`):** 감사 화면과 전송 기능은 그대로라서 기능이 깨지지 않는다.
- **템플릿 라이브러리와 `fill-WxH-cN` 필터:** 제거나 변경 사실을 찾지 못했다(추측). 근거가 없어서 문제로 못 올린다.
- **프런트 ☰ 단추와 Bootstrap 3.3.7, jQuery 1.12.4:** 저장소 안 `bakerydemo/static/`에 있는 파일이라 Wagtail과 Django 올리기와 직접 관계가 없다(추측).
- **픽스처(`bakerydemo.json`)의 `permission_type` 6건, `wagtailsearch.query` 3건, 문의 제출 `form_data`:** 현재 DB를 그대로 올리면 픽스처는 쓰이지 않는다. `load_initial_data`로 새 환경을 만들 때만 깨진다. `keep.md` 범위 밖이므로 필요해지면 올린다.
- **`RoutablePageMixin`, `serve_preview`:** `RoutablePageMixin`은 제거 계획이 없음으로 확인했다. `serve_preview`는 관리자 미리보기 범위 밖이다.
- **DB 리비전 0건:** 4.0의 `PageRevision`→`Revision` 변환 위험이 낮다는 뜻의 확인 결과라서 문제가 아니다.
- **API v2 폐지 예고(8.2부터 경고, 9.0에서 제거):** 목표인 8.1에서는 지원된다. 그 이후 올릴 때의 일이다.
- **편집자 사용자바:** 로그인한 편집자에게만 보이는 도구이고 범위 밖이다.

## 아직 못 정한 것

- 어떤 문제를 올릴지(「고르기 표」).
- 운영 범위(P14~P17)를 이번에 넣을지(`gap.md` 결정 대기 3번과 같다).
- 문제마다 완료 상태를 어디까지 요구할지. 이 문서의 완료 상태는 초안이다.

# 올리기를 막는 것과 깨질 위험 — Wagtail 8.1 · Django 6 · Python 3.12

작성일: 2026-12-09. 이 문서는 조사 결과만 담는다. 코드는 고치지 않았고 아무것도 설치하지 않았다.

- 기준: `notes/request.md`(요청), `notes/keep.md`(지킬 기능 체크리스트)
- 수준 표기: **확인** = 공식 문서나 코드에서 직접 본 것, **추측** = 직접 확인하지 못한 것
- 현재 설치된 판(`py -3.12 ..\setup\kituv.py pip list -p .venv`): `django 4.0.10`, `wagtail 2.16.3`, `wagtailfontawesome 1.1.4`, `django-debug-toolbar 3.8.1`, `pillow 9.5.0`
- 경로 줄임: `T/` = `bakerydemo/templates/`

## 먼저 알아둘 사실

- **Wagtail 8.1은 존재한다.** 업로드 2026-11-02, PyPI 최신은 8.1.1이다.
- **8.1의 요구 범위:** `Django>=5.2`(문서 표는 5.2, 6.0, 6.1), `Python>=3.11`(표는 3.11~3.15). 이 범위에 Python 3.12와 Django 6.0은 들어간다.
- **Django 6.0의 요구 범위:** Python 3.12 이상이다(Django 6.0 릴리스 노트).
- **문서의 권고:** 한 번에 한 feature 릴리스씩 올린다. 5.2에서 8.1로 바로 가는 경로는 권장하지 않는다.
- **단계별 제약:**
  - Wagtail 6.0~6.2는 Django 4.2와 5.0만 지원한다(지원 표).
  - Wagtail 7.2가 Django 6.0을 처음 지원한다.
  - Wagtail 8.1은 Python 3.10을 더 이상 지원하지 않는다.

## 표

| 구분 | 막음/위험 | 무엇이, 왜 (근거) | 영향 기능 | 수준 |
|---|---|---|---|---|
| 패키지 | **막음** | `requirements/base.txt:1`의 `Django>=4.0,<4.1`과 `:3`의 `wagtail>=2.16,<2.17`이 목표 버전과 충돌한다. Wagtail 8.1은 `Django>=5.2`를 요구한다(PyPI wagtail/8.1). | 전체 | 확인 |
| 패키지 | **막음** | `runtime.txt:1`은 Python 3.10.2, `Dockerfile:1`, `:33`은 Python 3.9다. Wagtail 8.1은 3.11 이상, Django 6.0은 3.12 이상이 필요하다. 키트 Python 3.12.10은 존재하고 SQLite 3.49.1이 딸려 있다(`py -3.12` 실측). | 전체(배포) | 확인 |
| 패키지 | **막음** | `requirements/base.txt:4`의 `wagtailfontawesome<1.2`에 설치된 1.1.4는 `wagtail_hooks.py:2`에서 `pkg_resources`를, `:10-14`에서 `wagtail.core.hooks`를 가져온다. 이 모듈은 Wagtail 5.0에서 제거되고 대체 임포트도 없어서 관리자 시작이 실패한다. 최신 1.2.1은 2020-01-20 릴리스로 Wagtail 8 지원 선언이 없다. | 전체, 프런트 아이콘 | 설치된 1.1.4는 확인, 1.2.1은 추측 |
| 패키지 | 깨짐 | 같은 패키지의 `templatetags/wagtailfontawesome.py:13`이 `format_html(mark_safe(...))`를 인자 없이 호출한다. Django가 인자 없는 호출을 5.0에서 지원 중단하고 6.0에서 제거한 것으로 기억하지만 릴리스 노트로는 확인하지 못했다. | `T/includes/head.html:30-31`(아이콘) | 호출은 확인, 제거 여부는 추측 |
| 패키지 | **막음** | `requirements/base.txt:5`의 `django-debug-toolbar<4`. 최신 9.0.0은 `django>=5.2`, 분류자에 Django 5.2, 6.0, 6.1이 있다. 3.x가 Django 6에서 도는지는 선언이 없다. `urls.py:5`, `:21`이 무조건 임포트하므로 빠지면 시작이 막힌다. | 전체 | 최신은 확인, 3.x는 추측 |
| 패키지 | **막음** | `requirements/production.txt:2`의 `elasticsearch==5.5.3`. 현행 백엔드는 `elasticsearch7/8/9`와 클라이언트 `>=7`만 있고 5.x 백엔드는 6.0에서 제거됐다. `settings/production.py:54`가 `elasticsearch5`를 쓴다. | 검색(운영) | 확인 |
| 패키지 | **막음(Windows)** | `production.txt:5`의 `uwsgi`는 PyPI 2.0.31에 소스 배포 파일 하나뿐이고 Windows 휠이 없다. 이 PC에서는 `requirements.txt` 전체가 설치되지 않을 것이다(빌드가 안 된다는 점은 추측). | 설치 | 휠 없음은 확인, 결과는 추측 |
| 패키지 | 깨짐 | `production.txt`의 `whitenoise<5.1`(:7), `boto3==1.9.189`(:8), `botocore<1.13`(:12), `django-storages<1.9`(:10), `django-redis==5.2.0`(:15), `dj-database-url==0.4.1`(:4), `django_cache_url==2.0.0`(:15), `google-cloud-storage==1.20.0`(:9)는 2016~2021년 판이다. 최신판의 Django 6.0 지원 표시는 `whitenoise 6.12`, `django-redis 7.0`(`Django>=5.2,<7`), `dj-database-url 3.1.2`, `django_cache_url 3.4.6`에서만 확인했다. `django-storages 1.14.6`은 6.0 표시가 없다. 고정판이 Python 3.12나 Django 6에서 동작하는지는 시험하지 않았다. | 운영 배포 전체 | 최신판은 확인, 고정판은 추측 |
| 패키지 | 주의 | 하위 의존성이 크게 오른다. `django-modelcluster` 5.3→`>=6.5`, `django-taggit` 2.1.0→`>=5.0`, `djangorestframework` 3.15.1→`>=3.18`, `django-filter` 21.1→`>=23.3`, `draftjs-exporter` 2.1.7→`>=7.3`, `beautifulsoup4` 4.9.3→`>=4.13.3`. 새로 `django-tasks`, `modelsearch`, `django-ninja`, `pydantic`, `laces`, `swapper`가 필요하다. 키트 잠금 파일 `lock-2022.txt`는 새로 만들어야 한다. | 전체 | 확인(요구 범위), 동작은 추측 |
| 코드 | **막음** | 앱 코드 9개 파일 14줄이 `wagtail.core.*`를 임포트한다(`base/blocks.py:3`, `base/models.py:16-17`, `base/templatetags/navigation_tags.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`, `:11`, `search/views.py:5`, `urls.py:9`, `base/management/commands/load_initial_data.py:8`). `settings/base.py:60`의 `'wagtail.core'` 앱도 같다. 이 모듈은 5.0에서 제거됐다. 새 경로는 `wagtail.models`, `wagtail.fields`, `wagtail.blocks`, `wagtail import urls`다. 마이그레이션 8개 파일도 `wagtail.core.blocks`, `wagtail.core.fields`를 쓴다. | 메뉴(`navigation_tags.py:3`), 검색, 전 화면 | 확인 |
| 코드 | **막음** | `StreamFieldPanel`(7곳), `ImageChooserPanel`(12곳), `SnippetChooserPanel`(`blog/models.py:38`)은 5.0에서 제거됐고 `wagtail.admin.edit_handlers`, `wagtail.images.edit_handlers`, `wagtail.snippets.edit_handlers` 모듈도 제거됐다. 모델 4개 파일(`base/models.py:8-19`, `blog/models.py:13-18`, `breads/models.py:7-14`, `locations/models.py:10-13`)이 시작 때 임포트 오류를 낸다. `PageChooserPanel`(`base/models.py:257`, `:269`, `:273`, `:277`)은 3.0에서 조건부로만 필요해졌다. | 전체(앱이 안 뜸), 관리자 편집 | 확인 |
| 코드 | 주의 | `classname="full"` 13곳은 4.0에서 지원이 제거됐다. 관리자 입력 화면의 배치에만 영향이 있다. `col6`, `collapsible collapsed`의 처리는 문서에서 확인하지 못했다. | 관리자 화면 | 확인(full), 추측(나머지) |
| 코드 | **막음** | `base/wagtail_hooks.py:1-2`, `:71-72`의 `wagtail.contrib.modeladmin`(5개 관리 화면: Country, BreadType, BreadIngredient, People, FooterText)은 6.0에서 제거됐다. `settings/base.py:57`에서도 빼야 한다. 대체는 `SnippetViewSet`이다. 같은 모델이 이미 `@register_snippet`으로도 등록돼 있다. | 관리자 화면 | 확인 |
| 코드 | 깨짐 | `search/views.py:6`의 `from wagtail.search.models import Query`는 6.0에서 `wagtail.contrib.search_promotions`로 이동했다. `settings/base.py:44`에는 이미 해당 앱이 들어 있다. 8.1에서의 현행 경로와 `Query.get`, `add_hit`의 유지 여부는 확인하지 못했다. | 검색 기록(`views.py:38-41`) | 이동은 확인, 8.1 경로는 추측 |
| 코드 | 깨짐 | 검색 본체가 7.2부터 외부 `ModelSearch` 라이브러리로 옮겨졌다. `index.SearchField`, `index.Indexed`, `wagtail.search.backends.database`는 현행 문서에 있다. `Page.objects.live().search()`의 `.live()` 조합은 문서에서 확인하지 못했다. 그 사이 5.0에서 검색 일치 방식이 바뀌었고 `partial_match`는 6.0에서 제거됐다. 인덱스 재작성이 필요할 수 있다(`load_initial_data.py:42`는 `update_index`를 실행한다). | 검색 결과(글, 빵, 매장) | 임포트는 확인, 결과 일치는 추측 |
| 코드 | 주의 | `wagtail.contrib.simple_translation`(`settings/base.py:59`)과 `wagtail.locales`(`:52`)는 현행 문서의 앱 목록에서 확인하지 못했다. `BASE_URL`(`settings/dev.py:8`, `production.py:34`)은 `WAGTAILADMIN_BASE_URL`로 이름이 바뀌었고 5.0에서 옛 이름은 인식되지 않는다(알림 메일 링크). | 관리자 알림 | `BASE_URL`은 확인, 앱 이름은 추측 |
| 코드 | **막음(운영)** | `settings/production.py:92`의 `STATICFILES_STORAGE`, `:101`, `:110`의 `DEFAULT_FILE_STORAGE`는 Django 5.1에서 제거됐다. 대체는 `STORAGES`다. 정적 파일 매니페스트와 S3/GCS 미디어 설정이 무시될 수 있다(무시된 뒤 동작은 추측). 또 `settings/base.py:152`의 `USE_L10N`은 5.0에서 설정이 제거됐다. 제거 뒤 날짜와 시간 서식 동작은 노트에 설명이 없다. | 운영 이미지 표시, 시간 표기 | 제거는 확인, 영향은 추측 |
| 코드 | 주의 | `locations/models.py:186`의 `datetime.now()`(시간대 없는 현재 시각)와 `settings/base.py:148`, `:154`의 `TIME_ZONE='UTC'`, `USE_TZ=True`는 릴리스 노트에서 연관된 변경을 찾지 못했다. `keep.md`에서 "가장 주의"라고 쓴 평가를 낮춘다. 서버 시계가 그대로면 같은 결과가 나올 가능성이 높다(추측). | 매장 영업 상태 | 추측 |
| 코드 | 주의 | 문의 폼은 3.0에서 보내는/받는 주소 검증이 생기고 제출 데이터가 JSON 필드가 된다(`base/models.py:342`). 6.0 이후 Django `send_mail` 위치 인자는 경고를 낸다. 이 프로젝트가 `send_mail`을 직접 호출하는 곳은 없다(검색 0건). | 문의 | 확인(변경), 영향은 추측 |
| 템플릿 | 주의 | `{% image %}`는 17개 템플릿에서 쓴다. 8.0에서 WebP/AVIF를 PNG로 바꾸지 않게 됐고, 7.3에서 `WAGTAILIMAGES_JPEG_QUALITY` 기본값이 85에서 76으로 바뀌었다. 크기는 같아도 새로 만든 렌디션의 화질과 용량이 달라질 수 있다. 현재 DB의 렌디션은 28개다. | 이미지가 있는 모든 화면 | 설정 변경은 확인, 화면 차이는 추측 |
| 템플릿 | 주의 | 문의 폼 템플릿(`T/base/form_page.html:37-48`)이 필드를 직접 렌더링한다. Django 5.0부터 잘못된 필드에 `aria-invalid="true"`가 붙는 등 HTML이 달라진다. 시간 표시(`T/locations/location_page.html:52`, `:55`), 날짜 표시(`T/blog/blog_page.html:28`)는 로케일 서식이라 문자열이 달라질 수 있다. | 문의, 매장, 블로그 | 폼 변경은 확인, 문자열은 추측 |
| 템플릿 | 주의 | 템플릿 라이브러리(`wagtailcore_tags`, `wagtailimages_tags`, `wagtailuserbar`)는 제거 사실을 찾지 못했다. 이 프로젝트에는 사용자바 훅 함수가 없다. `fill-WxH-cN` 필터 문법의 변경 여부는 문서에서 확인하지 못했다. | 전 화면 | 추측 |
| 프런트 | 낮음 | Bootstrap 3.3.7, jQuery 1.12.4, html5shiv, respond가 저장소 안 `bakerydemo/static/js/`, `css/`에 있다. ☰ 단추(`T/includes/header.html`의 `data-toggle="collapse"`)는 이 파일들로 동작하므로 Wagtail과 Django 업그레이드와 직접 관계가 없다. | 메뉴 ☰ | 확인(파일), 영향 없음은 추측 |
| 프런트 | 깨짐 | 아이콘 CSS는 `T/includes/head.html:30-31`의 `{% fontawesome_css %}`가 `wagtailfontawesome` 패키지의 `fontawesome.css`로 연결한다. 푸터 SNS와 빵부스러기 홈 아이콘이 이것에 의존한다(`T/includes/footer.html:9-27`, `T/tags/breadcrumbs.html:11`). 패키지가 막히면 이 아이콘도 사라진다. 대체 후보 `wagtail-font-awesome-svg` 2.0은 Wagtail 5~7만 분류자에 있다. | 푸터, 빵부스러기 | 확인(의존), 대체 가능성은 추측 |
| 데이터 | **깨짐** | 본문(StreamField) 컬럼 6개 테이블 모두 TEXT다(`base_standardpage`, `base_homepage`, `blog_blogpage`, `breads_breadpage`, `locations_locationpage`, `base_formpage`). 코드는 StreamField 정의 7곳 모두 `use_json_field`가 없다(`base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`). 5.0에서 `use_json_field=True`가 필수가 되고 마이그레이션이 필요하다. 6.0에서는 이 인자를 빼도 된다. 변환 뒤 본문 출력이 같은지가 핵심이다. | 모든 본문, 블록 5종 | 확인 |
| 데이터 | 주의 | DB 현황(실측): 페이지 31, 이미지 37, 렌디션 28, 문의 제출 1건, 검색어 3건, 리다이렉트 0건, 로케일 `en` 하나, `wagtailcore` 마이그레이션 68개 적용. 리비전은 0건이라 4.0의 `PageRevision`→`Revision` 변환 위험은 낮다. 문의 제출(`form_data`)은 3.0에서 JSON 필드로 바뀐다. | 문의 저장, 데이터 | 확인 |
| 데이터 | **깨짐(새 환경)** | 픽스처 `bakerydemo/base/fixtures/bakerydemo.json`에 `wagtailcore.grouppagepermission` 6건의 `permission_type`이 있다. 5.1에서 FK `permission`으로 바뀌었고 필드는 6.0에서 제거돼서 `load_initial_data`(`load_initial_data.py:41`)가 실패할 것이다. `wagtailsearch.query` 3건과 `wagtailforms.formsubmission`의 `form_data`(`:1136`, JSON 문자열)도 모델 이동과 JSON 필드 때문에 다르게 읽힐 수 있다. | 신규 환경 데이터 | 5.1 변경은 확인, 나머지는 추측 |
| 데이터 | 주의 | 태그 13건과 `django-taggit` 2.1.0→`>=5.0`, `django-modelcluster` 5.3→`>=6.5`의 마이그레이션이 같이 돈다. 태그 URL은 `tag.slug`로 만들어서(`blog/models.py:110`) 슬러그가 바뀌면 깨진다. | 블로그 태그 | 추측 |
| API | 주의 | `bakerydemo/api.py:12-14`의 세 엔드포인트 클래스 경로는 현행 문서에 그대로 있다. 8.1에서도 지원되지만 8.2부터 폐지 경고, 9.0에서 제거가 예고됐다. 현재 응답은 `meta.locale`이 목록과 상세에, 상세에는 `show_in_menus`, `seo_title`, `search_description`, `alias_of`, `parent`가 있다(실측). 8.1 문서의 기본 필드 목록에는 `alias_of`가 없다. | `/api/v2/…` 전체 | 경로는 확인, 응답 동일성은 추측 |

## 기능별 위험 정리 (`notes/keep.md` 기준)

- **메뉴·레이아웃(1번):** `wagtail.core` 임포트(`navigation_tags.py:3`)와 아이콘 패키지가 위험이다. ☰ 동작 자체는 위험이 안 보인다.
- **홈·블록·이미지(2번, 9번):** 본문 JSON 변환과 이미지 화질 기본값 변경이 위험이다. 임베드 블록은 6.3, 6.4에서 일부 oEmbed 제공자가 제거됐다. DB 본문에 임베드가 있는지는 확인하지 못했다.
- **블로그(3번):** 태그 라이브러리 승격이 위험(추측)이다. `RoutablePageMixin`은 제거 없음으로 확인했다.
- **빵(4번), 매장(5번):** 모델과 페이지 나누기는 위험이 안 보인다. 시간 표기 문자열과 이미지 화질은 달라질 수 있다.
- **검색(6번):** 가장 위험하다. 이동한 `Query`, 이관된 검색 엔진, 일치 방식이 모두 걸린다. 앞으로 결과를 직접 비교해야 한다.
- **문의(7번):** JSON 필드 변환과 폼 HTML 변화가 위험이다. 메일은 Django 6.1에서만 `MAILERS`로 경고를 피한다.
- **기타(8번), 보이지 않는 결과(10번):** 리다이렉트는 8.1에서 "공개 페이지만" 자동 생성하도록 바뀐다(DB의 리다이렉트는 0건). `/documents/…` 모듈 경로는 확인하지 못했다.
- **API(B), 데이터(C):** 위 표의 API 줄과 데이터 줄을 따른다.

## 조사 한계

- 각 조사가 읽은 범위는 릴리스 노트 본문뿐이고 패치 노트(예: 3.0.x, 8.1.1)는 읽지 않았다.
- Django 4.1, 5.0, 6.1의 "제거된 항목" 뒷부분은 요약 모델이 옮긴 것이라 원문과 대조하지 못했다.
- `wagtail.core` 모듈이 3.0에서 처음 이동한 시점의 공식 대응표와 `wagtail updatemodulepaths`가 마이그레이션 파일까지 고치는지는 확인하지 못했다.
- 고정된 구버전 패키지가 Python 3.12와 Django 6에서 실제로 도는지는 시험하지 않았다. 설치하지 않는 조건이라 문서와 PyPI 메타데이터로만 판단했다.

## 읽은 공식 자료
- Wagtail: `https://docs.wagtail.org/en/stable/releases/upgrading.html`(지원 표), `.../releases/3.0.html` ~ `8.1.html`(릴리스 노트), `.../topics/search/backends.html`, `.../topics/search/indexing.html`, `.../reference/settings.html`, `.../advanced_topics/api/v2/configuration.html`, `.../usage.html`, `.../getting_started/integrating_into_django.html`, `.../reference/contrib/sitemaps.html`, `.../redirects.html`
- Django: `https://docs.djangoproject.com/en/dev/releases/` 의 4.1, 4.2, 5.0, 5.1, 5.2, 6.0, 6.1 릴리스 노트
- PyPI: `https://pypi.org/pypi/<패키지>/json` (wagtail 8.1, 8.0, 7.2, wagtailfontawesome, wagtail-font-awesome-svg, django-debug-toolbar, django-dotenv, elasticsearch, dj-database-url, uwsgi, psycopg2, whitenoise, boto3, botocore, google-cloud-storage, django-storages, aws-requests-auth, django-redis, django_cache_url)

## 결정 대기
1. 올리기 전략: 문서 권고는 한 번에 한 feature 릴리스씩이지만 이 앱은 막히는 항목이 많아 단계가 15개 가까이 된다. "LTS 지점(4.1, 5.2, 6.3, 7.0, 7.4)마다 멈추고 회귀 시험"이 현실적이다. 이 방식으로 계획서를 만들지 정해야 한다.
2. `wagtailfontawesome` 처리: 대체 패키지(`wagtail-font-awesome-svg`)를 시험할지, Font Awesome CSS를 프로젝트 `static/`으로 가져와 템플릿 한 줄만 바꿀지 정해야 한다. 후자가 이 앱에는 더 단순해 보인다.
3. 운영 배포 설정(`production.py`, Dockerfile, uwsgi, Elasticsearch)을 이번 범위에 넣을지 정해야 한다. 사용자 기능에는 개발 설정(`dev.py`)과 DB 검색만 영향이 있어서 우선 제외를 추천한다.

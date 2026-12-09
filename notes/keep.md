# 유지할 기능 — 올리기 전후로 같아야 하는 것

목표: Wagtail 8.1 · Django 6 · Python 3.12로 올린다(`request.md`). 올리는 동안 아래가 그대로여야 한다.

- 출처 표시: **[요청]** 은 `notes/request.md`의 유지할 기능, **[추가]** 는 코드를 읽고 보탠 것이다.
- 근거: 코드 읽기(`urls.py`, `api.py`, `search/views.py`, 각 `models.py`, 템플릿, 템플릿태그). 앱을 띄워 확인한 것이 아니다. 화면 문구와 동작은 앱을 띄워 한 번 훑어서 확인해야 한다.
- 사용 방법: 올리기 전에 현재 값을 기록하고, 올린 뒤 같은 방법으로 비교한다.
- 범위: 사용자가 쓰는 화면과 외부 연동 API만 본다(관리자 화면 제외).

## A. 사용자 화면

### 1. 메뉴·공통 레이아웃
- [ ] **[요청]** 홈과 위 메뉴로 모든 화면에 간다.
- [ ] **[요청]** 좁은 화면에서는 ☰ 단추로 메뉴가 열린다. Bootstrap 3 + jQuery 1.12 정적 파일(`data-toggle="collapse"`)에 의존한다. 이 파일들이 바뀌면 깨진다.
- [ ] **[추가]** 메뉴에는 홈의 하위 페이지 중 "메뉴에 표시" 설정된 라이브 페이지만 나오고, 하위 메뉴가 있으면 드롭다운이 나온다. 확인: 전후 메뉴 항목 이름과 순서를 비교한다.
- [ ] **[추가]** 현재 페이지가 속한 메뉴 항목이 활성 표시가 된다(`url_path` 접두사 비교).
- [ ] **[추가]** 로고 "The Wagtail Bakery"가 `/`로 간다.
- [ ] **[추가]** 빵부스러기가 상위 경로를 보여 주고, 푸터에 등록된 `FooterText`가 나온다.
- [ ] **[추가]** 없는 주소에서 404 템플릿이 나온다.

### 2. 홈
- [ ] **[추가]** 히어로(문구, 버튼과 연결 링크), 프로모(제목, 문구), 추천 섹션 3개가 각각 지정한 페이지를 가리킨다.
- [ ] **[추가]** 추천 섹션별 개수와 카드 내용이 그대로다. 섹션 1은 4개, 섹션 2는 3개(제목과 소개 15단어), 섹션 3은 6개다. 관리자 도움말에는 섹션 1이 "three"로 적혀 있지만 실제 화면은 4개이므로 화면 기준으로 지킨다. 근거: `bakerydemo/templates/base/home_page.html:43`, `:83`, `:92`, `:108`, `bakerydemo/base/models.py:214`

### 3. 블로그
- [ ] **[요청]** 글 목록의 순서가 그대로이다. 코드상 `date_published` 내림차순이다. 확인: 전 목록의 글 제목 순서를 기록해 비교한다.
- [ ] **[요청]** 태그를 누르면 그 태그의 글만 남는다. 주소는 `<블로그 목록 주소>/tags/<slug>/`이고, 화면에 "Viewing all blog posts by 태그명"이 나온다.
- [ ] **[추가]** 라이브 글만 노출되고 비공개/초안 글은 목록에 나오지 않는다.
- [ ] **[추가]** 없는 태그 주소로 가면 안내 메시지를 띄우고 목록으로 되돌아간다.
- [ ] **[추가]** 태그 주소는 `get_tags`가 문자열로 직접 조립한다. URL 규칙이 바뀌면 틀어질 수 있다.
- [ ] **[추가]** 목록 상단의 태그가 중복 없이 정렬되어 나온다.
- [ ] **[추가]** 글 상세에 제목, 부제, 소개, 이미지, 본문(스트림 블록), 작성자(여러 명), 발행일, 태그가 보인다.

### 4. 빵
- [ ] **[요청]** 빵마다 원산지와 종류가 보인다. 목록 카드에는 값이 있을 때만 "Origin", "Type"이 보이고, 상세에는 원산지, 종류, 재료 목록이 나온다.
- [ ] **[추가]** 목록은 `first_published_at` 내림차순, 한 페이지 12개이다.
- [ ] **[추가]** 잘못된 `?page=` 값(숫자가 아님, 범위 초과)은 오류 없이 첫/마지막 페이지로 처리된다.
- [ ] **[추가]** 페이지 나누기 UI가 그대로다. 이전/다음 단추, 번호 링크, 현재 번호 강조가 있다. 번호 링크는 `?page=&page=N` 모양으로 나오지만 동작한다. 단추는 빵이 2개 이상이면 항상 나온다(`paginator.count`는 쪽수가 아니라 항목 수). 근거: `bakerydemo/templates/includes/pagination.html:5-31`, `:19`, `bakerydemo/templates/breads/breads_index_page.html:41-49`

### 5. 매장
- [ ] **[요청]** 영업시간(요일별 시간 또는 "Closed")이 보인다.
- [ ] **[요청]** 영업 상태 문구가 보인다. 영업 중이면 영업 중 문구가, 아니면 "Sorry, this location is currently closed"가 나온다.
- [ ] **[추가]** 영업 여부 판단은 서버의 `datetime.now()`(시간대 없는 현재 시각)로 계산한다. Django 6에서 시간대 설정이 바뀌면 결과가 달라질 수 있어 가장 주의할 항목이다. 확인: 같은 시각, 같은 요일 조건으로 전후를 비교한다.
- [ ] **[추가]** 매장 목록은 제목순이고, 각 항목의 "Map" 링크가 `google.com/maps/?q=위도,경도`로 간다. 상세 지도는 Google Maps 키로 그려진다.
- [ ] **[추가]** 상세에 주소가 줄바꿈을 유지한 채 나오고, 소개, 본문, 지도 마커 제목이 나온다. 근거: `bakerydemo/templates/locations/location_page.html:68-71`, `:37-39`, `:81-83`, `:105`
- [ ] **[추가]** 영업시간 표기 형식이 그대로다. 요일은 코드값(`MON` 등), 시간은 Django 시간 서식으로 나온다. 확인: 같은 매장의 시간 문자열을 전후로 비교한다. 근거: `bakerydemo/templates/locations/location_page.html:46`, `:52`, `:55`

### 6. 검색 (`/search/`)
- [ ] **[요청]** 검색하면 맞는 글 · 빵 · 매장이 나온다. 검색 대상 필드는 본문(블로그, 빵), 주소와 본문(매장)이다.
- [ ] **[추가]** 결과가 없으면 "No results found", 검색어를 비워 두면 안내 문구가 나온다.
- [ ] **[추가]** 한 페이지 10개이고 잘못된 페이지 번호는 오류 없이 처리된다. 단, 결과 화면에는 페이지 이동 링크가 없어서 11번째 이후 결과는 `?page=2` 주소로만 볼 수 있다(`bakerydemo/templates/search/search_results.html` 전체에 `pagination` 포함이 없다). 이 현재 동작을 그대로 지킨다.
- [ ] **[추가]** 기본 DB 검색은 위 세 모델을 코드에 직접 박아 검색하고, Elasticsearch 환경에서는 라이브 페이지 전체를 검색한다. 이 두 갈래가 전후에도 유지되는지 확인한다.
- [ ] **[추가]** 헤더 검색창이 `/search`(끝 슬래시 없음)로 보내는데도 결과 화면으로 이어진다.

### 7. 문의
- [ ] **[요청]** 문의를 보내면 감사 화면(`thank_you_text`)이 뜬다.
- [ ] **[추가]** 문의 폼의 필드가 설정대로 나오고, 필수값을 비우면 필드별 오류가 보인다.
- [ ] **[추가]** 전송하면 지정한 수신 주소와 제목으로 이메일이 발송된다. 화면에 보이지 않으므로 발송 설정(백엔드)을 따로 확인한다.

### 8. 기타 화면
- [ ] **[추가]** 일반 페이지(`StandardPage`)와 갤러리 페이지(`GalleryPage`, 컬렉션의 이미지 나열)가 열린다. 두 템플릿은 상세히 읽지 못했다. 데이터에 해당 페이지가 있는지는 따로 확인한다.
- [ ] **[추가]** `sitemap.xml`이 라이브 페이지 주소를 나열한다.

### 9. 본문 블록·이미지 (모든 페이지 공통)
- [ ] **[추가]** 스트림 블록 5종이 렌더링된다. 소제목(h2~h4), 문단(리치텍스트), 이미지, 인용문, 임베드다.
  - 소제목은 크기를 고르지 않으면 아무것도 출력하지 않는다(`bakerydemo/templates/blocks/heading_block.html:6-15`).
  - 이미지는 `캡션 - 출처`로 표시된다(`bakerydemo/templates/blocks/image_block.html:4-5`).
  - 임베드는 외부 oEmbed 연결이 필요하다(`bakerydemo/templates/blocks/embed_block.html:3`, `bakerydemo/settings/base.py:47`).
  - 근거: `bakerydemo/base/blocks.py:57-67`
- [ ] **[추가]** 이미지 자동 크기 변환(렌디션)이 화면마다 지정한 크기로 나온다. 확인: 이미지가 깨지지 않고 전후로 같은 크기인지 본다. 근거: `bakerydemo/templates/base/home_page.html:7`, `bakerydemo/templates/blog/blog_index_page.html:30`, `bakerydemo/templates/breads/breads_index_page.html:20`, `bakerydemo/templates/locations/locations_index_page.html:21`, `bakerydemo/templates/tags/gallery.html:4`

### 10. 화면에 안 보이는 결과와 주소
- [ ] **[추가]** 문의 제출 내용이 DB에 저장되어 관리자 Forms 화면에서 보인다. 받는 주소(`to_address`)가 있을 때만 메일이 나가고, 개발 환경은 메일이 콘솔로 출력된다. 확인: 문의를 보내기 전후로 제출 건수가 1 늘고, `to_address`를 비운 폼은 메일이 안 나간다. 근거: `bakerydemo/base/models.py:342`, `.venv/Lib/site-packages/wagtail/contrib/forms/models.py:256-268`, `:339-343`, `bakerydemo/settings/dev.py:5`
- [ ] **[추가]** 검색하면 검색어와 조회수가 기록된다. 확인: 검색 전후로 같은 검색어의 기록이 쌓인다. 근거: `bakerydemo/search/views.py:38-41`
- [ ] **[추가]** 관리자가 만든 리다이렉트가 동작한다. 근거: `bakerydemo/settings/base.py:87`
- [ ] **[추가]** 문서 다운로드 주소 `/documents/…`가 열린다. 지금 DB의 문서는 0건이라(API `total_count: 0` 실측) 문서를 하나 올려서 확인해야 한다. 근거: `bakerydemo/urls.py:18`
- [ ] **[추가]** 각 페이지의 주소(경로)가 그대로이고 비공개 페이지는 404다. 외부 링크와 `sitemap.xml`이 이 주소에 기대고 있다. 확인: 전후로 페이지 주소 목록을 뽑아 비교한다. 근거: `bakerydemo/urls.py:52`

## B. 외부 연동 API (`/api/v2/`)
`api.py`가 세 엔드포인트를 등록하고 `api_fields`는 따로 지정하지 않았다. 그래서 Wagtail 기본 응답이 곧 계약이다.

- [ ] **[요청]** `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다.
  - 최상위 구조: `meta.total_count`, `items`
  - 각 항목(실측): `id`, `title`, `meta.type`, `meta.detail_url`, `meta.html_url`, `meta.slug`, `meta.first_published_at`, `meta.locale`
  - `meta.locale`은 `WAGTAIL_I18N_ENABLED = True`(`bakerydemo/settings/base.py:189`) 때문에 나오는 것으로 보인다. 처음 체크리스트에서는 빠져 있었다.
  - `meta.type`이 `blog.BlogPage`, `breads.BreadPage` 같은 앱.모델 이름 그대로인지 본다.
- [ ] **[추가]** 상세 `/api/v2/pages/<id>/` 응답의 `meta`에는 목록보다 `show_in_menus`, `seo_title`, `search_description`, `alias_of`, `parent`가 더 있다(실측). 이 앱은 `api_fields`를 따로 지정하지 않는다(`bakerydemo/api.py:12-14`).
- [ ] **[추가]** `?type=`, `?fields=`, `?order=`, `?limit=&offset=`, `?locale=`가 같은 방식으로 동작한다. `?locale=`은 실측하지 못했다.
- [ ] **[추가]** `/api/v2/images/` 항목은 `id`, `title`, `meta.type`, `meta.detail_url`, `meta.tags`, `meta.download_url`이 나온다(실측). `/api/v2/documents/`는 지금 0건이다.
- [ ] **[추가]** 비교 방법: 올리기 전에 위 주소들의 JSON을 파일로 저장해 두고, 올린 뒤 같은 요청의 결과를 비교한다. `detail_url`/`html_url`은 호스트 이름이 환경마다 달라지므로 같은 호스트 조건에서 비교한다.

## C. 데이터
- [ ] **[요청]** DB의 페이지와 이미지가 그대로다. 기준값은 페이지 31, 이미지 37이다(`check_setup.py`가 점검한다).
- [ ] **[추가]** 기준값을 두 가지로 나누어 적는다. DB 페이지는 31이고 `/api/v2/pages/`의 `total_count`는 30이다(실측). 차이는 루트 페이지가 API에서 빠지기 때문으로 보이며, 이 이유는 아직 확인하지 않았다.
- [ ] **[추가]** 올리기 전에 `bakerydemodb`를 복사해 두고, 올린 뒤 같은 조회로 개수와 제목을 비교한다.

## 뒤로 미룬 항목 (낮은 우선순위)
위 목록에 넣지 않고 보류한 것이다. 필요해지면 위로 옮긴다.
- [ ] 홈 히어로 CTA 링크가 없으면 링크 없이 문구만 나온다(`bakerydemo/templates/base/home_page.html:15-21`). 홈 본문(스트림)이 있으면 렌더링된다(`:65-74`).
- [ ] 블로그 목록 카드: 이미지, 제목, 소개 15단어, "발행일 by 저자"가 나오고 글이 없으면 안내 문구가 나온다(`bakerydemo/templates/blog/blog_index_page.html:27-45`, `:48-51`).
- [ ] 블로그 글 상세의 작성자 아바타(50×50)와 이름(`bakerydemo/templates/blog/blog_page.html:17-23`).
- [ ] 태그 주소가 슬러그 없이 `/tags/`이면 안내 메시지 없이 목록으로 되돌아간다(`bakerydemo/blog/models.py:181`, `:186-191`).
- [ ] 날짜 표기 문자열(로케일 서식): `bakerydemo/templates/blog/blog_page.html:28`, `bakerydemo/templates/blog/blog_index_page.html:39`, `bakerydemo/settings/base.py:146`.
- [ ] 빵 상세의 이미지(width-500), 소개, 본문(`bakerydemo/templates/breads/bread_page.html:13-22`, `:29`).
- [ ] 매장 목록 카드의 이미지(660×270)와 주소(`bakerydemo/templates/locations/locations_index_page.html:21`, `:27`).
- [ ] 검색 결과 항목 표시 형식: "You searched for “…”", 라벨(Blog post: / Location: / Bread), 링크, 요약(`bakerydemo/templates/search/search_results.html:15`, `:20-26`, `:27`, `:29`).
- [ ] 브라우저 탭 제목(`Wagtail demo bakery` + `seo_title` 또는 `title`), `meta description`, 본문 클래스 `template-<모델 이름>`(`bakerydemo/templates/includes/head.html:11-23`, `bakerydemo/templates/base.html:7`).
- [ ] 히어로 헤더가 이미지 유무에 따라 둘로 갈린다(`bakerydemo/templates/base/include/header-hero.html:3-29`). 블로그 상세, 갤러리, 문의 화면과 감사 화면이 쓴다.
- [ ] 갤러리 캡션은 이미지 제목이고 한 줄에 2개씩 나온다(`bakerydemo/templates/tags/gallery.html:5`, `:8`).
- [ ] 아이콘 표시(푸터 SNS, 빵부스러기 홈 아이콘)는 `wagtailfontawesome` 패키지에 의존한다(`bakerydemo/templates/includes/head.html:30-31`, `bakerydemo/templates/includes/footer.html:9-27`, `bakerydemo/templates/tags/breadcrumbs.html:11`). 이 패키지가 목표 버전에서 동작하는지 확인하지 못했다.
- [ ] 편집자 사용자바(로그인한 편집자에게만 보임): `bakerydemo/templates/base.html:8`.

## 제외한 것
- 쓰이지 않는 템플릿: `bakerydemo/templates/tags/sidebar_menu.html`, `bakerydemo/templates/tags/table_of_contents_menu.html`, `bakerydemo/templates/search/search_box.html`. 어디서도 불러오지 않는다(참조 검색 0건).
- DEBUG 모드에서만 열리는 개발용 경로: `favicon.ico`(`bakerydemo/urls.py:39`), `/test404/`, `/test500/`.
- 관리자 화면과 미리보기: 요청 범위(사용자 화면과 API) 밖이다.

## 미확인 사항
- 목표 버전 조합("Wagtail 8.1 · Django 6")이 실제로 존재하고 서로 호환되는지는 PyPI에서 확인하지 못했다.
- 위 체크리스트의 현재 값(메뉴 순서, 글 순서, API JSON)은 아직 기록하지 않았다.
- API 필드 목록은 `/api/v2/pages/`, 상세, `/api/v2/images/`, `/api/v2/documents/`를 읽기 전용으로 실측한 값이다. 앞의 20개 항목만 보았으므로 블로그, 문의 같은 다른 페이지 유형의 `meta.type` 값은 확인하지 못했다.
- 검색과 문의 제출은 DB에 기록이 남아서 실행하지 않았다. 이 두 항목은 코드 읽기로만 확인했다.

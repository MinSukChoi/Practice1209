"""기능 중심 테스트의 공통 부품.

지키는 것은 「옳은 동작」이 아니라 「지금(2022 원본) 동작」이다. 원본의 버그도 그대로 지키고 BUG 표시를 단다.
기대값(`tests/expected/*.json`)은 원본(태그 legacy-start + .venv)이 실제로 낸 출력이다. 테스트는 읽기만 한다.

확인은 유저가 보는 글 · 순서 · 링크로 한다. HTML 세부(클래스 · 태그 중첩)는 비교하지 않는다.
수집 함수(`COLLECTORS`)는 한 줄(keep.md의 한 줄)에 하나씩 있고, 테스트와 기대값 추출이 같은 함수를 쓴다.
"""
import json
import re
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

from bs4 import BeautifulSoup
from django.core import mail
from django.core.management import call_command
from django.test import Client, TestCase, override_settings

EXPECTED_DIR = Path(__file__).resolve().parent / "expected"
HOST = "127.0.0.1:8000"  # 원본 서버가 쓰는 사이트 주소(예제 데이터의 Site)

COLLECTORS = {}


def collector(key):
    def deco(fn):
        COLLECTORS[key] = fn
        return fn
    return deco


# ---------------------------------------------------------------- 시각 고정
# 영업 여부는 locations/models.py의 `datetime.now()`(시간대 없는 현재 시각)로 정한다.
# 그 모듈의 `datetime` 이름만 바꿔 시각을 고정한다(앱 코드는 고치지 않는다).
DAY_INDEX = {"MON": 0, "TUES": 1, "WED": 2, "THUR": 3, "FRI": 4, "SAT": 5, "SUN": 6}
MONDAY = datetime(2022, 4, 11)  # 월요일


def at(day, hour=12, minute=0, second=0):
    return MONDAY + timedelta(days=DAY_INDEX[day], hours=hour, minutes=minute, seconds=second)


def frozen(now):
    class Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return now
    return mock.patch("bakerydemo.locations.models.datetime", Frozen)


# ---------------------------------------------------------------- 화면 읽기
def _norm(s):
    return re.sub(r"\s+", " ", s).strip()


def fname(src):
    """이미지 파일 이름. 크기 변환본 이름 끝의 무작위 7자(_ITnEaqg)는 실행마다 달라서 뺀다."""
    return re.sub(r"_[A-Za-z0-9]{7}(?=\.\w+$)", "", Path(src or "").name)


def lines_of(node):
    out = []
    for s in node.find_all(string=True):
        if s.parent.name in ("script", "style", "noscript", "title"):
            continue
        if type(s).__name__ in ("Comment", "Doctype"):
            continue
        t = _norm(s)
        if t:
            out.append(t)
    return out


def links_of(node):
    return [[_norm(a.get_text(" ")), a.get("href")] for a in node.find_all("a", href=True)]


def soup_of(resp):
    return BeautifulSoup(resp.content, "html.parser")


def region(soup, name):
    node = soup.find(name)
    return node if node is not None else soup


def main_snap(resp):
    """본문(main)에 보이는 글과 링크."""
    node = region(soup_of(resp), "main")
    return {"status": resp.status_code, "lines": lines_of(node), "links": links_of(node)}


def full_snap(resp):
    """응답 전체: 상태, 이동 주소, 화면 제목, 본문 글 · 링크."""
    soup = soup_of(resp)
    node = region(soup, "main")
    title = soup.find("title")
    return {
        "status": resp.status_code,
        "location": resp.headers.get("Location") if resp.status_code in (301, 302) else None,
        "title": _norm(title.get_text()) if title else None,
        "lines": lines_of(node),
        "links": links_of(node),
    }


def nav_tree(ul):
    items = []
    for li in ul.find_all("li", recursive=False):
        a = li.find("a", href=True)
        sub = li.find("ul")
        items.append({
            "text": _norm(a.get_text(" ")) if a else None,
            "href": a.get("href") if a else None,
            "sub": nav_tree(sub) if sub else [],
        })
    return items


def main_nav(soup):
    return soup.find("nav", id="main-navigation")


def all_urls():
    from wagtail.core.models import Page
    return sorted(p.url for p in Page.objects.live().exclude(depth=1) if p.url)


# ---------------------------------------------------------------- 데이터
class SiteTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(`load_initial_data`)를 테스트 DB에 넣는다. 미디어는 임시 폴더."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.TemporaryDirectory()
        cls._override = override_settings(MEDIA_ROOT=cls._media.name)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        cls._media.cleanup()

    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)

    def setUp(self):
        self.client = Client(HTTP_HOST=HOST)


def load_expected(key):
    return json.loads((EXPECTED_DIR / (key + ".json")).read_text(encoding="utf-8"))


def run_collector(key, client):
    return json.loads(json.dumps(COLLECTORS[key](client), ensure_ascii=False))


# ================================================================ A. 사용자 화면
PAGES = ["/", "/breads/", "/blog/", "/locations/", "/gallery/", "/contact-us/", "/about/"]


@collector("A1-1")
def a1_1(c):
    """메뉴: 홈과 위 메뉴로 모든 화면에 간다."""
    out = {"nav": {}, "followed": {}}
    for url in PAGES:
        nav = main_nav(soup_of(c.get(url)))
        out["nav"][url] = links_of(nav)
    for _, href in out["nav"]["/"]:
        r = c.get(href)
        out["followed"][href] = [r.status_code, full_snap(r)["title"]]
    return out


@collector("A1-2")
def a1_2(c):
    """좁은 화면의 ☰ 단추: 단추 · 접히는 메뉴 · Bootstrap 3 / jQuery 1.12 정적 파일."""
    from django.contrib.staticfiles import finders
    soup = soup_of(c.get("/"))
    btn = soup.find("button", attrs={"data-toggle": "collapse"})
    scripts = [Path(s["src"]).name for s in soup.find_all("script", src=True)]
    return {
        "button": btn is not None,
        "button_label": btn.get("aria-label") if btn else None,
        "button_target": btn.get("data-target") if btn else None,
        "target_exists": bool(btn and soup.select_one(btn.get("data-target"))),
        "scripts": scripts,
        "static_found": {n: bool(finders.find("js/" + n)) for n in scripts if n.endswith(".js") and "jquery" in n or "bootstrap" in n},
    }


@collector("A1-3")
def a1_3(c):
    """메뉴 항목: '메뉴에 표시'된 라이브 페이지만, 하위가 있으면 드롭다운. 이름과 순서."""
    out = {}
    for url in ("/", "/breads/"):
        nav = main_nav(soup_of(c.get(url)))
        out[url] = nav_tree(nav.find("ul"))
    return out


@collector("A1-4")
def a1_4(c):
    """현재 페이지가 속한 메뉴 항목이 활성 표시."""
    out = {}
    urls = PAGES + all_urls()
    for url in sorted(set(urls)):
        nav = main_nav(soup_of(c.get(url)))
        if nav is None:
            continue
        out[url] = [_norm(li.find("a").get_text(" ")) for li in nav.find("ul").find_all("li", recursive=False)
                    if "active" in li.get("class", [])]
    return out


@collector("A1-5")
def a1_5(c):
    """로고 'The Wagtail Bakery'가 /로 간다."""
    out = {}
    for url in PAGES:
        soup = soup_of(c.get(url))
        out[url] = [a.get("href") for a in soup.find_all("a", href=True) if _norm(a.get_text()) == "The Wagtail Bakery"]
    return out


@collector("A1-6")
def a1_6(c):
    """빵부스러기가 상위 경로를 보이고, 푸터에 FooterText가 나온다."""
    out = {}
    for url in ["/", "/breads/", "/breads/anadama-bread/", "/blog/wild-yeast/", "/locations/hofn/", "/about/"]:
        soup = soup_of(c.get(url))
        crumb = soup.find("ol", class_="breadcrumb")
        footer = soup.find("footer")
        out[url] = {
            "breadcrumb": [[_norm(li.get_text(" ")), (li.find("a") or {}).get("href")] for li in crumb.find_all("li")] if crumb else [],
            "footer": lines_of(footer) if footer else [],
        }
    return out


@collector("A1-7")
def a1_7(c):
    """없는 주소에서 404 화면."""
    return {u: full_snap(c.get(u)) for u in ["/no-such-page/", "/breads/no-such-bread/", "/blog/tags/x/y/z/"]}


# ---- 홈
@collector("A2-1")
def a2_1(c):
    """히어로(문구 · 버튼 · 링크) · 프로모 · 추천 섹션이 지정한 페이지를 가리킨다."""
    r = c.get("/")
    snap = main_snap(r)
    soup = soup_of(r)
    hero = soup.find(class_="home-hero")
    return {
        "snap": snap,
        "hero": {"lines": lines_of(hero), "links": links_of(hero)} if hero else None,
        "targets": {href: c.get(href).status_code for _, href in snap["links"] if href and href.startswith("/")},
    }


@collector("A2-2")
def a2_2(c):
    """추천 섹션별 개수와 카드 내용. BUG: 관리자 도움말은 섹션 1을 'three'라 쓰는데 화면은 4개."""
    soup = soup_of(c.get("/"))
    main = region(soup, "main")
    groups, cur = {}, None
    for el in main.descendants:
        name = getattr(el, "name", None)
        if name in ("h2",):
            cur = _norm(el.get_text(" "))
            groups.setdefault(cur, [])
        elif name == "a" and cur is not None and el.get("href") and _norm(el.get_text(" ")):
            groups[cur].append([_norm(el.get_text(" ")), el.get("href")])
    return {"groups": groups, "counts": {k: len(v) for k, v in groups.items()}}


# ---- 블로그
def blog_index(c):
    return c.get("/blog/")


def tag_hrefs(c):
    snap = main_snap(blog_index(c))
    return [l for l in snap["links"] if "/tags/" in (l[1] or "")]


@collector("A3-1")
def a3_1(c):
    """블로그 글 목록의 순서."""
    soup = soup_of(blog_index(c))
    return {"links": [l for l in main_snap(blog_index(c))["links"] if "/tags/" not in (l[1] or "")],
            "lines": main_snap(blog_index(c))["lines"]}


@collector("A3-2")
def a3_2(c):
    """태그를 누르면 그 태그의 글만 남는다. 'Viewing all blog posts by 태그명'."""
    out = {}
    for text, href in tag_hrefs(c):
        out[href] = full_snap(c.get(href))
    return out


@collector("A3-3")
def a3_3(c):
    """라이브 글만 노출. 비공개로 돌린 글은 목록에도 주소에도 없다."""
    from bakerydemo.blog.models import BlogPage
    post = BlogPage.objects.get(slug="wild-yeast")
    before = main_snap(blog_index(c))["links"]
    post.unpublish()
    after = main_snap(blog_index(c))["links"]
    tagpages = {href: [l[0] for l in main_snap(c.get(href))["links"]] for _, href in tag_hrefs(c)}
    return {"before": before, "after": after, "detail_status": c.get("/blog/wild-yeast/").status_code, "tag_pages": tagpages}


@collector("A3-4")
def a3_4(c):
    """없는 태그 주소: 안내 메시지를 띄우고 목록으로 되돌아간다. (/tags/ 는 메시지 없이 되돌아감)"""
    out = {}
    for url in ["/blog/tags/no-such-tag/", "/blog/tags/"]:
        r = c.get(url)
        out[url] = {"status": r.status_code, "location": r.headers.get("Location")}
        f = c.get(url, follow=True)
        out[url]["followed"] = full_snap(f)
    return out


@collector("A3-5")
def a3_5(c):
    """태그 주소는 문자열로 조립된다(get_tags). 링크의 주소 모양."""
    return {"tag_links": tag_hrefs(c)}


@collector("A3-6")
def a3_6(c):
    """목록 상단의 태그가 중복 없이 정렬되어 나온다."""
    texts = [t for t, _ in tag_hrefs(c)]
    return {"tags": texts, "unique": len(texts) == len(set(texts)), "sorted": texts == sorted(texts)}


@collector("A3-7")
def a3_7(c):
    """글 상세: 제목 · 부제 · 소개 · 이미지 · 본문 · 작성자 · 발행일 · 태그."""
    from bakerydemo.blog.models import BlogPage
    out = {}
    for p in BlogPage.objects.order_by("slug"):
        r = c.get(p.url)
        out[p.url] = full_snap(r)
        out[p.url]["images"] = [fname(i["src"]) for i in soup_of(r).find_all("img") if i.get("src")]
    return out


# ---- 빵
def make_breads(n, start=0):
    """원본 데이터 위에 빵을 더 만든다(한 페이지 12개 확인용). 발행 시각은 고정한다."""
    from bakerydemo.breads.models import BreadPage, BreadsIndexPage
    from wagtail.core.models import Page
    idx = BreadsIndexPage.objects.get()
    made = []
    for i in range(start, start + n):
        p = BreadPage(title="Extra bread %02d" % i, slug="extra-bread-%02d" % i)
        idx.add_child(instance=p)
        p.save_revision().publish()
        Page.objects.filter(pk=p.pk).update(first_published_at=datetime(2022, 6, 1) + timedelta(days=i))
        made.append(p.pk)
    return made


@collector("A4-1")
def a4_1(c):
    """빵마다 원산지와 종류. 목록 카드에는 값이 있을 때만 Origin · Type, 상세에는 원산지 · 종류 · 재료."""
    from bakerydemo.breads.models import BreadPage
    out = {"index": main_snap(c.get("/breads/")), "details": {}}
    for p in BreadPage.objects.order_by("slug"):
        out["details"][p.url] = full_snap(c.get(p.url))
    return out


@collector("A4-1b")
def a4_1b(c):
    """원산지와 종류가 비어 있는 빵: 목록 카드에 Origin · Type이 나오지 않는다."""
    make_breads(1)
    snap = main_snap(c.get("/breads/"))
    return {"index_lines": snap["lines"], "detail": full_snap(c.get("/breads/extra-bread-00/"))}


@collector("A4-2")
def a4_2(c):
    """목록은 first_published_at 내림차순, 한 페이지 12개."""
    out = {"default": main_snap(c.get("/breads/"))}
    make_breads(13)  # 11 + 13 = 24개 → 2쪽
    out["page1"] = main_snap(c.get("/breads/"))
    out["page2"] = main_snap(c.get("/breads/?page=2"))
    out["page3"] = main_snap(c.get("/breads/?page=3"))
    return out


@collector("A4-3")
def a4_3(c):
    """잘못된 ?page= 값은 오류 없이 첫/마지막 쪽으로 처리된다."""
    make_breads(13)
    out = {}
    for q in ["abc", "0", "-1", "999", "", "1.5"]:
        r = c.get("/breads/", {"page": q})
        out[q] = main_snap(r)
    return out


@collector("A4-4")
def a4_4(c):
    """페이지 나누기 UI. BUG: 번호 링크가 ?page=&page=N 모양, 이전/다음 단추는 빵이 2개 이상이면 항상 나온다."""
    def pag(resp):
        nav = soup_of(resp).find("nav", attrs={"aria-label": "Pagination"})
        if nav is None:
            return None
        items = []
        for li in nav.find_all("li"):
            a = li.find("a")
            items.append({"text": _norm(li.get_text(" ")), "href": a.get("href") if a else None,
                          "classes": sorted(li.get("class", []))})
        return items
    out = {"fixture_p1": pag(c.get("/breads/"))}
    make_breads(13)
    out["p1"] = pag(c.get("/breads/"))
    out["p2"] = pag(c.get("/breads/?page=2"))
    out["p2_via_numbered_link"] = main_snap(c.get("/breads/?page=&page=2"))["lines"]
    return out


# ---- 매장
def location_pages():
    from bakerydemo.locations.models import LocationPage
    return list(LocationPage.objects.order_by("slug"))


def hours_lines(resp):
    soup = soup_of(resp)
    return [_norm(t.get_text(" ")) for t in soup.find_all("time")]


@collector("A5-1")
def a5_1(c):
    """영업시간(요일별 시간 또는 Closed)."""
    return {p.url: hours_lines(c.get(p.url)) for p in location_pages()}


def status_line(resp):
    for l in lines_of(region(soup_of(resp), "main")):
        if "currently" in l:
            return l
    return None


@collector("A5-2")
def a5_2(c):
    """영업 상태 문구. 시각 고정: 열고 닫는 시각 · 그 앞뒤 1초 · 요일별 낮."""
    out = {}
    for p in location_pages():
        rows = list(p.hours_of_operation.all())
        times = {}
        for d in DAY_INDEX:
            times[d + " 12:00"] = at(d, 12)
            times[d + " 00:00"] = at(d, 0)
        for h in rows:
            for label, t in (("open", h.opening_time), ("close", h.closing_time)):
                if t is None:
                    continue
                base = at(h.day, t.hour, t.minute, t.second)
                times["%s %s -1s" % (h.day, label)] = base - timedelta(seconds=1)
                times["%s %s" % (h.day, label)] = base
                times["%s %s +1s" % (h.day, label)] = base + timedelta(seconds=1)
        out[p.url] = {}
        for label in sorted(times):
            with frozen(times[label]):
                out[p.url][label] = status_line(c.get(p.url))
    return out


@collector("A5-3")
def a5_3(c):
    """영업 여부는 서버의 datetime.now()(시간대 없는 현재 시각)로 계산한다. 같은 시각 · 같은 요일 조건."""
    out = {}
    for p in location_pages():
        out[p.url] = {}
        for d in DAY_INDEX:
            for hh in (6, 9, 17, 23):
                with frozen(at(d, hh, 30)):
                    out[p.url]["%s %02d:30" % (d, hh)] = p.is_open()
    return out


@collector("A5-4")
def a5_4(c):
    """매장 목록은 제목순이고 Map 링크가 google.com/maps/?q=위도,경도로 간다."""
    return main_snap(c.get("/locations/"))


@collector("A5-5")
def a5_5(c):
    """상세: 주소(줄바꿈 유지) · 소개 · 본문 · 지도 마커 제목."""
    out = {}
    for p in location_pages():
        r = c.get(p.url)
        soup = soup_of(r)
        addr = soup.find("address")
        scripts = " ".join(s.get_text() for s in soup.find_all("script") if "google.maps" in s.get_text())
        out[p.url] = {
            "snap": main_snap(r),
            "address_html_lines": [x.strip() for x in str(addr).replace("<br/>", "\n").replace("<br>", "\n").split("\n")] if addr else None,
            "marker_title": re.findall(r"title: '([^']*)'", scripts),
            "latlng": re.findall(r"(lat|lng): ([-\d.]+)", scripts),
        }
    return out


@collector("A5-6")
def a5_6(c):
    """영업시간 표기: 요일은 코드값(MON), 시간은 Django 시간 서식."""
    out = {}
    for p in location_pages():
        soup = soup_of(c.get(p.url))
        out[p.url] = [[_norm(t.find(class_="day").get_text()), _norm(t.find(class_="hours").get_text())]
                      for t in soup.find_all("time")]
    return out


# ---- 검색
def search(c, **params):
    return c.get("/search/", params)


def search_summary(resp):
    soup = soup_of(resp)
    node = region(soup, "main")
    items = []
    for li in node.find_all("li"):
        a = li.find("a")
        items.append({"label": _norm(li.find("h4").get_text(" ")) if li.find("h4") else None,
                      "text": _norm(a.get_text(" ")) if a else None,
                      "href": a.get("href") if a else None,
                      "summary": _norm(li.get_text(" "))})
    return {"status": resp.status_code, "lines": lines_of(node), "items": items,
            "title": _norm(soup.find("title").get_text()) if soup.find("title") else None}


SEARCH_TERMS = ["bread", "baking", "yeast", "Iceland", "chocolate", "london", "Reykjavik", "Hofn", "flour", "a"]


@collector("A6-1")
def a6_1(c):
    """검색하면 맞는 글 · 빵 · 매장이 나온다."""
    return {q: search_summary(search(c, q=q)) for q in SEARCH_TERMS}


@collector("A6-2")
def a6_2(c):
    """결과가 없으면 'No results found', 검색어를 비우면 안내 문구."""
    return {q: search_summary(search(c, q=q)) for q in ["zzzzzzzz", ""]} | {"(no q)": search_summary(c.get("/search/"))}


@collector("A6-3")
def a6_3(c):
    """한 페이지 10개. BUG: 결과 화면에 페이지 이동 링크가 없어서 11번째 이후는 ?page=2 주소로만 보인다."""
    out = {}
    make_breads(15)  # 예제 데이터는 결과가 7개 이하라, 'Extra bread' 15개를 더해 10개 넘는 검색을 만든다
    for q in SEARCH_TERMS + ["Extra bread"]:
        p1 = search_summary(search(c, q=q))
        n = len(p1["items"])
        out[q] = {"page1_count": n, "page2": search_summary(search(c, q=q, page=2)),
                  "bad_page": search_summary(search(c, q=q, page="abc")),
                  "far_page": search_summary(search(c, q=q, page=99)),
                  "has_pagination_nav": soup_of(search(c, q=q)).find("nav", attrs={"aria-label": "Pagination"}) is not None}
    return out


@collector("A6-4")
def a6_4(c):
    """기본 DB 검색 갈래: 글 · 빵 · 매장만 찾는다(일반 · 갤러리 · 문의 페이지는 결과에 없다). Elasticsearch 갈래는 이 PC에 없어 확인하지 않는다."""
    out = {}
    for q in ["Contact", "About", "Gallery", "Welcome", "Breads", "Locations", "Blog"]:
        out[q] = [i["text"] for i in search_summary(search(c, q=q))["items"]]
    return out


@collector("A6-5")
def a6_5(c):
    """헤더 검색창이 /search(끝 슬래시 없음)로 보내도 결과 화면으로 이어진다."""
    soup = soup_of(c.get("/"))
    form = soup.find("form", class_="search")
    r = c.get("/search", {"q": "bread"})
    rf = c.get("/search", {"q": "bread"}, follow=True)
    return {"form_action": form.get("action"), "input_name": form.find("input").get("name"),
            "status": r.status_code, "location": r.headers.get("Location"),
            "followed": search_summary(rf)}


# ---- 문의
def contact_form(c):
    soup = soup_of(c.get("/contact-us/"))
    form = soup.find("form", attrs={"role": "form"})
    return soup, form


FORM_DATA = {"subject": "Hello", "your_name": "Tester", "your_email": "tester@example.com",
             "purpose": "Question", "body": "Please call me."}


def field_names(form):
    names = []
    for el in form.find_all(["input", "textarea", "select"]):
        n = el.get("name")
        if n and n != "csrfmiddlewaretoken" and el.get("type") != "submit":
            names.append(n)
    return names


@collector("A7-1")
def a7_1(c):
    """문의를 보내면 감사 화면이 뜬다."""
    r = c.post("/contact-us/", FORM_DATA)
    return {"status": r.status_code, "snap": full_snap(r)}


@collector("A7-2")
def a7_2(c):
    """문의 폼의 필드가 설정대로 나오고, 필수값을 비우면 필드별 오류가 보인다."""
    soup, form = contact_form(c)
    labels = [[_norm(l.get_text(" ")), l.get("for")] for l in form.find_all("label")]
    options = [_norm(o.get_text()) for o in form.find_all("option")]
    out = {"names": field_names(form), "labels": labels, "options": options,
           "required_marks": [_norm(s.get_text()) for s in form.find_all(class_="required")],
           "empty_post": {}}
    r = c.post("/contact-us/", {})
    out["empty_post"] = {"status": r.status_code, "lines": lines_of(region(soup_of(r), "main")),
                         "after_names": field_names(soup_of(r).find("form", attrs={"role": "form"}))}
    for name in FORM_DATA:
        data = dict(FORM_DATA)
        data.pop(name)
        r = c.post("/contact-us/", data)
        out["missing_" + name] = {"status": r.status_code,
                                  "lines": lines_of(region(soup_of(r), "main"))}
    return out


@collector("A7-3")
def a7_3(c):
    """전송하면 지정한 수신 주소와 제목으로 이메일이 발송된다."""
    mail.outbox.clear()
    c.post("/contact-us/", FORM_DATA)
    return [{"to": m.to, "from": m.from_email, "subject": m.subject, "body": m.body} for m in mail.outbox]


# ---- 기타
@collector("A8-1")
def a8_1(c):
    """일반 페이지(StandardPage)와 갤러리 페이지(GalleryPage)가 열린다."""
    out = {}
    for url in ["/about/", "/gallery/"]:
        r = c.get(url)
        out[url] = full_snap(r)
        out[url]["images"] = [fname(i["src"]) for i in soup_of(r).find_all("img") if i.get("src")]
    return out


@collector("A8-2")
def a8_2(c):
    """sitemap.xml이 라이브 페이지 주소를 나열한다."""
    r = c.get("/sitemap.xml")
    locs = sorted(re.findall(r"<loc>([^<]*)</loc>", r.content.decode()))
    return {"status": r.status_code, "content_type": r.headers.get("Content-Type"), "locs": locs}


# ---- 본문 블록 · 이미지
@collector("A9-1")
def a9_1(c):
    """스트림 블록 5종(소제목 h2~h4 · 문단 · 이미지 · 인용문 · 임베드)이 렌더링된다. 이미지는 '캡션 - 출처'."""
    from bakerydemo.base.models import HomePage
    from bakerydemo.blog.models import BlogPage
    from bakerydemo.breads.models import BreadPage
    from bakerydemo.locations.models import LocationPage
    from bakerydemo.base.models import StandardPage
    out = {}
    for model in (BlogPage, BreadPage, LocationPage, StandardPage, HomePage):
        for p in model.objects.order_by("slug"):
            r = c.get(p.url)
            soup = soup_of(r)
            node = region(soup, "main")
            out[p.url] = {
                "headings": [[h.name, _norm(h.get_text(" "))] for h in node.find_all(["h2", "h3", "h4"])],
                "paragraphs": [_norm(x.get_text(" ")) for x in node.find_all("p")],
                "blockquotes": [_norm(x.get_text(" ")) for x in node.find_all("blockquote")],
                "figcaptions": [_norm(x.get_text(" ")) for x in node.find_all("figcaption")],
                "iframes": [i.get("src") for i in node.find_all("iframe")],
            }
    return out


@collector("A9-2")
def a9_2(c):
    """이미지 자동 크기 변환(렌디션): 화면마다 지정한 크기로 나온다."""
    out = {}
    for url in ["/", "/blog/", "/breads/", "/locations/", "/gallery/", "/blog/wild-yeast/",
                "/breads/anadama-bread/", "/locations/hofn/"]:
        soup = soup_of(c.get(url))
        out[url] = [[fname(i.get("src")), i.get("width"), i.get("height")] for i in soup.find_all("img")]
        bg = re.findall(r"background-image:\s*url\('([^']*)'\)", str(soup))
        out[url].append(["bg"] + [fname(b) for b in bg])
    return out


# ---- 화면에 안 보이는 결과와 주소
@collector("A10-1")
def a10_1(c):
    """문의 제출 내용이 DB에 저장된다(제출 건수 +1). 받는 주소가 있을 때만 메일이 나간다."""
    from bakerydemo.base.models import FormPage
    from wagtail.contrib.forms.models import FormSubmission
    page = FormPage.objects.get()
    before = FormSubmission.objects.count()
    mail.outbox.clear()
    c.post("/contact-us/", FORM_DATA)
    after = FormSubmission.objects.count()
    sent = len(mail.outbox)
    sub = FormSubmission.objects.latest("id")
    saved = json.loads(sub.form_data)
    page.to_address = ""
    page.save()
    mail.outbox.clear()
    c.post("/contact-us/", FORM_DATA)
    return {"before": before, "after": after, "mails_with_to_address": sent,
            "saved_fields": sorted(saved), "saved": saved,
            "after_no_to": FormSubmission.objects.count(), "mails_without_to_address": len(mail.outbox)}


@collector("A10-2")
def a10_2(c):
    """검색하면 검색어와 조회수가 기록된다."""
    from wagtail.search.models import Query
    def snap():
        return {q.query_string: sum(d.hits for d in q.daily_hits.all()) for q in Query.objects.all()}
    out = {"before": snap()}
    search(c, q="chocolate")
    search(c, q="chocolate")
    search(c, q="Newquery")
    search(c, q="")
    out["after"] = snap()
    return out


@collector("A10-3")
def a10_3(c):
    """관리자가 만든 리다이렉트가 동작한다(지금 DB에는 0건 → 하나 만들어 본다)."""
    from wagtail.contrib.redirects.models import Redirect
    from wagtail.core.models import Page, Site
    before = Redirect.objects.count()
    site = Site.objects.get(is_default_site=True)
    target = Page.objects.get(slug="about").specific
    Redirect.objects.create(old_path="/old-about", redirect_page=target, is_permanent=True, site=site)
    Redirect.objects.create(old_path="/old-away", redirect_link="https://example.com/away", is_permanent=False)
    out = {"before": before}
    for u in ["/old-about", "/old-about/", "/old-away", "/not-a-redirect"]:
        r = c.get(u)
        out[u] = {"status": r.status_code, "location": r.headers.get("Location")}
    return out


@collector("A10-4")
def a10_4(c):
    """문서 다운로드 주소 /documents/…가 열린다(지금 DB에는 0건 → 하나 올려 본다)."""
    from django.core.files.base import ContentFile
    from wagtail.documents.models import Document
    doc = Document(title="Sample doc")
    doc.file.save("sample.txt", ContentFile(b"hello document"))
    doc.save()
    r = c.get("/documents/%d/sample.txt" % doc.id)
    body = b"".join(r.streaming_content) if getattr(r, "streaming", False) else r.content
    return {"status": r.status_code, "disposition": r.headers.get("Content-Disposition"), "body": body.decode(),
            "missing": c.get("/documents/9999/none.txt").status_code}


@collector("A10-5")
def a10_5(c):
    """각 페이지의 주소(경로)가 그대로이고, 비공개 페이지는 404."""
    from wagtail.core.models import Page
    out = {"urls": all_urls()}
    page = Page.objects.get(slug="wild-yeast")
    out["live_status"] = {u: c.get(u).status_code for u in out["urls"]}
    page.unpublish()
    out["unpublished"] = c.get("/blog/wild-yeast/").status_code
    return out


# ================================================================ B. API
API_QUERIES = [
    "/api/v2/pages/",
    "/api/v2/pages/?limit=3",
    "/api/v2/pages/?limit=3&offset=3",
    "/api/v2/pages/?order=-title&limit=5",
    "/api/v2/pages/?order=title&limit=5",
    "/api/v2/pages/?type=blog.BlogPage",
    "/api/v2/pages/?type=breads.BreadPage&limit=4",
    "/api/v2/pages/?type=locations.LocationPage",
    "/api/v2/pages/?type=base.FormPage",
    "/api/v2/pages/?type=base.StandardPage",
    "/api/v2/pages/?type=base.GalleryPage",
    "/api/v2/pages/?type=base.HomePage",
    "/api/v2/pages/?fields=title,slug&limit=3",
    "/api/v2/pages/?fields=*&type=blog.BlogPage&limit=2",
    "/api/v2/pages/?locale=en",
    "/api/v2/pages/?locale=fr",
    "/api/v2/pages/?slug=anpan",
    "/api/v2/pages/?search=bread",
]


def api_get(c, url):
    r = c.get(url)
    try:
        body = json.loads(r.content)
    except ValueError:
        body = r.content.decode()
    return {"status": r.status_code, "body": body}


def page_ids(c):
    ids = []
    for offset in (0, 20):  # 한 번에 최대 20개
        ids += [i["id"] for i in json.loads(c.get("/api/v2/pages/?limit=20&offset=%d" % offset).content)["items"]]
    return ids


@collector("B-1")
def b_1(c):
    """/api/v2/pages/ 응답의 항목 이름과 값이 그대로다."""
    return {"list": api_get(c, "/api/v2/pages/"), "second": api_get(c, "/api/v2/pages/?offset=20")}


@collector("B-2")
def b_2(c):
    """상세 /api/v2/pages/<id>/ 응답."""
    return {str(i): api_get(c, "/api/v2/pages/%d/" % i) for i in page_ids(c)}


@collector("B-3")
def b_3(c):
    """?type= ?fields= ?order= ?limit=&offset= ?locale= 쿼리."""
    return {u: api_get(c, u) for u in API_QUERIES}


@collector("B-4")
def b_4(c):
    """/api/v2/images/ 와 /api/v2/documents/."""
    out = {"images": api_get(c, "/api/v2/images/"), "images_2": api_get(c, "/api/v2/images/?offset=20"),
           "documents": api_get(c, "/api/v2/documents/")}
    ids = [i["id"] for i in out["images"]["body"]["items"]][:3]
    out["image_detail"] = {str(i): api_get(c, "/api/v2/images/%d/" % i) for i in ids}
    return out


@collector("B-5")
def b_5(c):
    """같은 호스트 조건에서 비교한다: detail_url / html_url의 호스트."""
    items = json.loads(c.get("/api/v2/pages/?limit=3").content)["items"]
    return [[i["meta"]["detail_url"], i["meta"]["html_url"]] for i in items]


# ================================================================ C. 데이터
@collector("C-1")
def c_1(c):
    """DB의 페이지와 이미지가 그대로다. (예제 데이터 기준)"""
    from wagtail.core.models import Page
    from wagtail.images.models import Image
    return {"pages": Page.objects.count(), "images": Image.objects.count(),
            "page_titles": [[p.depth, p.specific_class.__name__, p.title, p.url_path] for p in Page.objects.order_by("path")],
            "image_titles": sorted(i.title for i in Image.objects.all())}


@collector("C-2")
def c_2(c):
    """DB 페이지 수와 API total_count의 차이(루트 페이지가 API에서 빠진다)."""
    from wagtail.core.models import Page
    total = json.loads(c.get("/api/v2/pages/").content)["meta"]["total_count"]
    return {"db_pages": Page.objects.count(), "api_total_count": total}


@collector("C-3")
def c_3(c):
    """같은 조회로 개수와 제목을 비교한다: 유형별 페이지 수와 제목."""
    from wagtail.core.models import Page
    out = {}
    for p in Page.objects.order_by("path"):
        out.setdefault(p.specific_class.__name__, []).append(p.title)
    return out

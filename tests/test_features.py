"""기능 중심 테스트 — keep.md의 한 줄이 테스트 하나다.

지키는 것은 「지금(2022 원본) 동작」이다. 기대값은 `tests/expected/<번호>.json`(원본이 낸 출력)이고 읽기만 한다.
번호는 notes/keep.md의 절과 줄 순서다(A1-1 = 「A. 1. 메뉴」의 첫 줄). 테스트 이름의 `bug`는 원본의 버그를 그대로 지킨다는 표시다.
"""
from . import support
from .support import SiteTestCase, COLLECTORS, load_expected, run_collector

# 원본의 버그(옳은 동작이 아니라 지금 동작을 지킨다)
KNOWN_BUGS = {
    "A2-2": "관리자 도움말은 섹션 1을 three라 쓰는데 화면은 4개다",
    "A4-4": "번호 링크가 ?page=&page=N 모양이고, 이전/다음 단추는 빵이 2개 이상이면 항상 나온다",
    "A6-3": "결과 화면에 페이지 이동 링크가 없어 11번째 이후는 ?page=2 주소로만 보인다",
}

SECTIONS = {
    "Menu": ["A1-%d" % i for i in range(1, 8)],
    "Home": ["A2-1", "A2-2"],
    "Blog": ["A3-%d" % i for i in range(1, 8)],
    "Bread": ["A4-1", "A4-1b", "A4-2", "A4-3", "A4-4"],
    "Location": ["A5-%d" % i for i in range(1, 7)],
    "Search": ["A6-%d" % i for i in range(1, 6)],
    "Inquiry": ["A7-1", "A7-2", "A7-3"],
    "Misc": ["A8-1", "A8-2", "A9-1", "A9-2"],
    "Hidden": ["A10-%d" % i for i in range(1, 6)],
    "Api": ["B-%d" % i for i in range(1, 6)],
    "Data": ["C-1", "C-2", "C-3"],
}


def make_test(key):
    def test(self):
        expected = load_expected(key)
        actual = run_collector(key, self.client)
        self.assertEqual(actual, expected, "%s: 원본이 낸 출력과 다르다" % key)
    suffix = "_bug" if key in KNOWN_BUGS else ""
    test.__name__ = "test_%s%s" % (key.lower().replace("-", "_"), suffix)
    test.__doc__ = COLLECTORS[key].__doc__ + ((" [BUG 유지: %s]" % KNOWN_BUGS[key]) if key in KNOWN_BUGS else "")
    return test


for _name, _keys in SECTIONS.items():
    _ns = {make_test(k).__name__: make_test(k) for k in _keys}
    globals()["%sFeatureTests" % _name] = type("%sFeatureTests" % _name, (SiteTestCase,), _ns)

del _name, _keys, _ns

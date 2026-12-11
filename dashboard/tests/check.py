import re
import sys

from harness import Browser, event_with, golden, request, service

with service(sys.argv[1]) as port:
    browser = Browser(port)
    assert "0 healthy | 0 unavailable" in browser.request("/")[2]
    with browser.events() as push:
        assert request(port, "/probe/healthy")[0] == 200
        assert "1 healthy | 0 unavailable" in event_with(push, "1 healthy | 0 unavailable")
        assert request(port, "/probe/unavailable")[0] == 503
        assert request(port, "/probe/unavailable")[0] == 503
        event_with(push, "1 healthy | 2 unavailable")
    status, _, metrics = request(port, "/metrics")
    assert status == 200 and "http_request_duration_microseconds_total" in metrics
    lines = [line for line in metrics.splitlines() if line.startswith("http_requests_total")]
    assert len(lines) == 2
    status, _, page = browser.request("/")
    assert status == 200
    counters = re.search(r'<p[^>]*>(1 healthy \| 2 unavailable)</p>', page)
    assert counters, page
    golden("dashboard.txt", counters[1] + "\n" + "\n".join(sorted(lines)) + "\n")

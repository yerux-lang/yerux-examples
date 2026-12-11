"""Process, loopback HTTP and golden support for example smoke tests."""
from contextlib import contextmanager
import http.client
import json
import os
from pathlib import Path
import select
import subprocess

ENV = {**os.environ, "EXAMPLE_SESSION_KEY": "test fixture only - never use this key for deployment",
       "EXAMPLE_ADMIN_PASSWORD": "fixture password 123"}


@contextmanager
def service(binary, *args):
    with subprocess.Popen([binary, "serve", "0", *args], stdout=subprocess.PIPE, env=ENV) as child:
        try:
            ready, _, _ = select.select([child.stdout], [], [], 10)
            assert ready, "Server never announced its port"
            message = child.stdout.readline().decode().strip()
            assert message.startswith("listening "), message
            yield int(message.split()[1])
        finally:
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


def request(port, path, method="GET", payload=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        fields = dict(headers or {})
        data = payload
        if payload is not None and not isinstance(payload, (str, bytes)):
            data = json.dumps(payload)
            fields.setdefault("Content-Type", "application/json")
        conn.request(method, path, body=data, headers=fields)
        res = conn.getresponse()
        return res.status, dict(res.getheaders()), res.read().decode()
    finally:
        conn.close()


def call(binary, *args, stdin=None):
    return subprocess.run([binary, *map(str, args)], input=stdin, capture_output=True,
                          text=True, check=True, timeout=15, env=ENV)


def golden(name, actual):
    path = Path("expected", name)
    if os.environ.get("UPDATE_CAPTURES") == "1":
        path.write_bytes(actual.encode())
        return
    expected = path.read_bytes().decode()
    assert expected == actual, f"Capture {name} differs:\n{actual}"


def header(headers, name):
    return next(value for key, value in headers.items() if key.lower() == name.lower())


class Browser:
    def __init__(self, port):
        self.port = port
        self.cookie = ""

    def request(self, path, fields=None):
        from urllib.parse import urlencode

        headers = {"Cookie": self.cookie} if self.cookie else {}
        if fields is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        status, response, body = request(self.port, path, "GET" if fields is None else "POST",
                                         None if fields is None else urlencode(fields), headers)
        if any(key.lower() == "set-cookie" for key in response):
            self.cookie = header(response, "Set-Cookie").split(";", 1)[0]
        return status, response, body

    def admin_form(self, path, **fields):
        import re

        status, _, body = self.request(path)
        assert status == 200, (path, status, body)
        token = re.search(r'name="csrf_token" value="([^"]+)"', body)
        assert token, body
        return self.request(path, {"csrf_token": token[1], **fields})

    def login(self):
        status, _, body = self.admin_form("/accounts/login/", username="editor",
                                           password=ENV["EXAMPLE_ADMIN_PASSWORD"])
        assert status == 303, (status, body)

    def reactive(self, action, **fields):
        import re

        status, _, body = self.request("/")
        assert status == 200
        token = re.search(r'data-rx-token="([^"]+)"', body)
        assert token, body
        return self.request("/", {"__rx_token": token[1], "__rx_kind": "submit",
                                  "__rx_action": action, **fields})

    @contextmanager
    def events(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=8)
        try:
            conn.request("GET", "/", headers={"Cookie": self.cookie, "Accept": "text/event-stream"})
            result = conn.getresponse()
            assert result.status == 200, result.status
            assert result.getheader("Content-Type").startswith("text/event-stream")
            yield result
        finally:
            conn.close()


def event_with(response, phrase):
    for _ in range(40):
        raw = response.readline().decode()
        if not raw:
            break
        if raw.startswith("data:") and phrase in raw:
            return raw
    raise AssertionError(f"SSE did not contain {phrase!r}")

import subprocess
import sys

from harness import Browser, ENV, event_with, golden, request, service

binary = sys.argv[1]
with service(binary) as port:
    assert request(port, "/socket")[0] != 200
    handshake = {
        "Connection": "Upgrade", "Upgrade": "websocket", "Sec-WebSocket-Version": "13",
        "Sec-WebSocket-Key": "dGhlIHNhbXBsZSBub25jZQ==", "Origin": "https://elsewhere.example",
    }
    assert request(port, "/socket", headers=handshake)[0] == 403
    browser = Browser(port)
    assert "Workshop chat" in browser.request("/")[2]
    status, _, _ = browser.reactive("say", name="", message="Invalid")
    assert status == 422, status
    with browser.events() as stream:
        with subprocess.Popen([binary, "client", str(port), "Ada", "Hello from desktop", "2"],
                              env=ENV, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as client:
            try:
                event_with(stream, "Hello from desktop")
                status, _, fragment = browser.reactive("say", name="Lin", message="Hello from <web>")
                assert status == 200 and "Hello from &lt;web&gt;" in fragment, (status, fragment)
                event_with(stream, "Hello from &lt;web&gt;")
                output, error = client.communicate(timeout=8)
                assert client.returncode == 0, error
            finally:
                if client.poll() is None:
                    client.terminate()
                    client.wait(timeout=5)
    golden("conversation.ascii", output)
    page = browser.request("/")[2]
    assert "Hello from &lt;web&gt;" in page and "Hello from desktop" in page

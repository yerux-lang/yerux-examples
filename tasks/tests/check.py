import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from harness import call, golden, request, service

binary = sys.argv[1]
with TemporaryDirectory() as temp:
    path = Path(temp)
    server = str(path / "server.json")
    ada = str(path / "ada.json")
    jo = str(path / "jo.json")

    def desktop(port, cache, lines):
        return call(binary, "--cache", cache, "--port", port, "--interactive", stdin=lines + "\nquit\n")

    with service(binary, server) as port:
        assert request(port, "/tasks", "PUT", "invalid", {"Content-Type": "text/plain"})[0] == 415
        assert request(port, "/tasks", "PUT", {"tasks": []})[0] == 400
        desktop(port, ada, 'new Plan release\nbody "Publish the release notes."\nsync')
        desktop(port, jo, "sync\nnew Offline draft")
        captured = desktop(port, ada, "toggle\nsync")
        assert not captured.stderr
        golden("board.ascii", captured.stdout)
        clash = desktop(port, jo, "sync")
        assert "Conflict: local edits kept" in clash.stderr
        assert "Offline draft" in Path(jo).read_text()
        assert not desktop(port, jo, "use-remote").stderr
    with service(binary, server) as port:
        status, _, raw = request(port, "/tasks")
        data = json.loads(raw)
        assert status == 200 and data["revision"] == 2
        assert data["tasks"] == [{"id": 1, "title": "Plan release", "body": "Publish the release notes.", "done": True}]
        assert "pending" not in data
        exported = json.loads(Path(jo).read_text())
        assert exported["tasks"] == data["tasks"]

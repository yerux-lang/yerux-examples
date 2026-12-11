from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from harness import Browser, call, golden, request, service

binary = sys.argv[1]
with TemporaryDirectory() as root:
    db = str(Path(root) / "editorial.db")
    call(binary, "seed", db)
    call(binary, "admin", db, "editor")
    with service(binary, db) as port:
        status, _, article = request(port, "/posts/hello")
        assert status == 200 and "&lt;workshop&gt;" in article
        assert request(port, "/posts/next")[0] == 404
        assert request(port, "/admin/post/")[0] == 303
        editor = Browser(port)
        editor.login()
        assert editor.request("/admin/post/2/", {"title": "No CSRF"})[0] == 403
        status, _, body = editor.admin_form("/admin/post/2/", slug="next", title="Next issue",
                                            body="The next issue is here.", published="true")
        assert status == 303, (status, body)
        assert request(port, "/posts/next")[0] == 200
    with service(binary, db) as port:
        status, _, home = request(port, "/")
        assert status == 200
        golden("index.html", home)
        assert "The next issue is here." in request(port, "/posts/next")[2]

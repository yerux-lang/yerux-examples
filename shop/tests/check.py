from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory

from harness import Browser, call, golden, request, service

binary = sys.argv[1]
with TemporaryDirectory() as root:
    db = str(Path(root) / "shop.db")
    call(binary, "seed", db)
    call(binary, "seed", db)
    call(binary, "admin", db, "editor")
    with service(binary, db) as port:
        status, _, body = request(port, "/api/products")
        assert status == 200 and len(json.loads(body)["products"]) == 2, (status, body)
        assert request(port, "/api/orders", "POST", {"product": 0})[0] == 400
        assert request(port, "/admin/product/")[0] == 303
        editor = Browser(port)
        editor.login()
        assert "Pocket notebook" in editor.request("/admin/product/")[2]
        status, _, body = editor.admin_form("/admin/product/1/", name="Pocket notebook",
                                            cents="475", stock="2")
        assert status == 303, (status, body)

        capture = call(binary, "buy", port, 1).stdout
        assert "Order #1 confirmed" in capture, capture
        golden("order.ascii", capture)
        svg = call(binary, "catalog", port, "--svg").stdout
        assert svg.startswith("<svg") and "475 cents" in svg
        if os.environ.get("YONDER_GTK_SMOKE") == "1":
            subprocess.run(["/usr/bin/python3", "desktop.py", binary, str(port), "--smoke"],
                           check=True, timeout=10)

        def buy_last(_):
            return request(port, "/api/orders", "POST", {"product": 2})[0]

        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(buy_last, range(2))) == [201, 409]
    with service(binary, db) as port:
        body = json.loads(request(port, "/api/products")[2])
        assert [(row["cents"], row["stock"]) for row in body["products"]] == [(475, 1), (325, 0)]
        editor = Browser(port)
        editor.login()
        assert "2 rows" in editor.request("/admin/receipt/")[2]

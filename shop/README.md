# Stationery shop

Yurt stores inventory and receipts in a local database and generates an
authenticated admin panel. Yawl exposes that same catalogue over JSON. A
native Yerux client builds the catalogue and checkout views with Yonder.
The GTK shell displays the Yonder SVG and provides Refresh and Buy controls.

```sh
yerux build --locked --native src/main.yx -o /tmp/example-shop
export EXAMPLE_SESSION_KEY="$(openssl rand -hex 32)"
read -rs EXAMPLE_ADMIN_PASSWORD; export EXAMPLE_ADMIN_PASSWORD
/tmp/example-shop seed /tmp/stationery.db
/tmp/example-shop admin /tmp/stationery.db editor
unset EXAMPLE_ADMIN_PASSWORD
/tmp/example-shop serve 8081 /tmp/stationery.db
```

Open `http://127.0.0.1:8081/admin/` to edit products or view receipts.
In a second terminal, start the desktop client with GTK 3, PyGObject and
the GdkPixbuf SVG loader installed.

```sh
/usr/bin/python3 desktop.py /tmp/example-shop 8081
```

The same client supports headless output.

```sh
/tmp/example-shop catalog 8081
/tmp/example-shop buy 8081 1
/tmp/example-shop catalog 8081 --svg > /tmp/catalog.svg
```

The API provides `GET /api/products` and `POST /api/orders` with
`{"product":1}`. Checkout creates one receipt and decrements stock in the
same transaction. Payments are simulated. The test edits a price through
the authenticated panel, checks that concurrent orders cannot oversell
the last unit, restarts the server and verifies the stored state.

[Checkout capture](expected/order.ascii) · [Integration test](tests/check.py)

# Yerux examples

Five applications combining the [Yerux](https://github.com/yerux-lang/yerux)
frameworks. Each directory has its own manifest, a locked dependency graph,
a guide and a test that builds the native executable, drives it over loopback
and compares a reproducible capture.

| Application | Frameworks | Captured output |
| --- | --- | --- |
| [Stationery shop](shop/) | Yurt models and admin, Yawl JSON API, Yonder desktop client | [Checkout](shop/expected/order.ascii) |
| [Workshop chat](chat/) | Yawl WebSocket endpoint, Yarrow web UI, Yonder client | [Conversation](chat/expected/conversation.ascii) |
| [Workshop journal](blog/) | Yurt editorial admin, Yoke landing and articles | [Published index](blog/expected/index.html) |
| [Service dashboard](dashboard/) | Yawl Prometheus metrics, Yarrow live UI | [Counters](dashboard/expected/dashboard.txt) |
| [Task desk](tasks/) | Yoke JSON API, Yonder offline client | [Synced board](tasks/expected/board.ascii) |

## Run the checks

On Linux x86-64, install [Yerux 2.1.0](https://github.com/yerux-lang/yerux/releases/tag/v2.1.0)
and have Git and Python 3 available.

```sh
git clone https://github.com/yerux-lang/yerux-examples.git
cd yerux-examples
bash check.sh
```

The checks use temporary databases and automatically assigned loopback ports.
`YONDER_GTK_SMOKE=1 bash check.sh` also loads the shop's Yonder SVG with
GTK 3 and GdkPixbuf. GitHub Actions runs this mode and uploads the captures.
Use `UPDATE_CAPTURES=1 bash check.sh` to refresh the captures after an intentional UI change.

Yawl and Yarrow use published Git tags. Yurt, Yoke and Yonder use Git
dependencies whose exact public commits are recorded in each `yerux.lock`.
All builds use `--locked`. To update a dependency, run `yerux update` from
its app directory, review the lockfile diff and run the checks again.

The examples listen on `127.0.0.1`. Yurt and Yarrow sessions use
`EXAMPLE_SESSION_KEY`. The shop and journal also read
`EXAMPLE_ADMIN_PASSWORD` when creating an admin. Generate secrets privately
and keep local databases outside version control.

[MIT license](LICENSE).

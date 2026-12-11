# Task desk

A native Yonder workspace adapted from Yonder's
[Ynotesync](https://github.com/yerux-lang/yonder/tree/1d6d803e62e199f1b06c878ae7d9f6b85cf8102c/examples/ynotesync).
The Yoke API stores tasks on disk and checks a revision on each write.
The client can add, rename, complete, reopen and delete tasks offline,
and sync them over HTTP when the local server is available.

```sh
yerux build --locked --native src/main.yx -o /tmp/example-tasks
export EXAMPLE_SESSION_KEY="$(openssl rand -hex 32)"
/tmp/example-tasks serve 8085 /tmp/tasks-server.json
```

Open an offline cache and enter commands.

```sh
/tmp/example-tasks --interactive --cache /tmp/tasks-ada.json --port 8085
```

```text
new Plan release
body "Publish the release notes."
toggle
sync
show
quit
```

Use `open ID` to select a task, `search TEXT` to filter, `export`
to recover a local draft and `use-remote` to explicitly replace the
offline cache after a conflict. A stale write returns HTTP 409 and keeps
the draft. The demo shares a single task list over loopback.

[Synced board capture](expected/board.ascii) · [Integration test](tests/check.py)

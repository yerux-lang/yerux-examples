# Workshop chat

A Yarrow page and Yawl WebSocket connections share a room. The browser
submits with its Yarrow session and event token and receives live page
updates via server-sent events. The native Yonder client sends and receives
messages over the Yawl WebSocket.

```sh
yerux build --locked --native src/main.yx -o /tmp/example-chat
export EXAMPLE_SESSION_KEY="$(openssl rand -hex 32)"
/tmp/example-chat serve 8082
```

Open `http://127.0.0.1:8082/`. In another terminal run:

```sh
/tmp/example-chat client 8082 Ada 'Hello from desktop' 2
```

Send a reply in the browser after Ada's message appears. The native
client renders both messages and exits. Use `1` to exit after the echo, or
append `--svg` to render an SVG instead of text. The WebSocket protocol at
`/socket` takes a JSON text frame with `name` and `message` fields and
broadcasts plain-text frames to connected clients. History is in memory
and bounded to the latest 100 messages.

The wire test checks a native-to-browser message and a browser-to-native
reply, cross-origin handshake refusal, and HTML escaping.

[Conversation capture](expected/conversation.ascii) · [Integration test](tests/check.py)

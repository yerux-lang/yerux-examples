# Service dashboard

Yawl counts requests and latency for two probe routes. Its Prometheus
endpoint exposes counters and total request time. Yarrow publishes a
live view of the probe counts over server-sent events.

```sh
yerux build --locked --native src/main.yx -o /tmp/example-dashboard
export EXAMPLE_SESSION_KEY="$(openssl rand -hex 32)"
/tmp/example-dashboard serve 8084
```

Open `http://127.0.0.1:8084/` and send traffic in another terminal.

```sh
curl http://127.0.0.1:8084/probe/healthy
curl http://127.0.0.1:8084/probe/unavailable
curl http://127.0.0.1:8084/metrics
```

The simulated probes return 200 and 503 respectively. The browser
updates when a probe completes. Scraping metrics does not change the
probe counters. The integration test holds an event stream open while
sending probes and captures only the deterministic counters.

[Dashboard capture](expected/dashboard.txt) · [Integration test](tests/check.py)

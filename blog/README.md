# Workshop journal

Yoke renders the public index and article routes. Editors sign in to a
Yurt-generated admin that writes post titles, slugs, bodies and publication
status to the database read by Yoke.

```sh
yerux build --locked --native src/main.yx -o /tmp/example-blog
export EXAMPLE_SESSION_KEY="$(openssl rand -hex 32)"
read -rs EXAMPLE_ADMIN_PASSWORD; export EXAMPLE_ADMIN_PASSWORD
/tmp/example-blog seed /tmp/journal.db
/tmp/example-blog admin /tmp/journal.db editor
unset EXAMPLE_ADMIN_PASSWORD
/tmp/example-blog serve 8083 /tmp/journal.db
```

Visit `http://127.0.0.1:8083/` and `/admin/post/`. Edit the draft
named “Next issue,” tick Published and save. It appears on the public
landing and at `/posts/next`. Use lowercase ASCII letters, digits and
hyphens in a public slug. The integration test publishes a draft through
the CSRF-protected admin form and checks that it survives a restart.

[Public index capture](expected/index.html) · [Integration test](tests/check.py)

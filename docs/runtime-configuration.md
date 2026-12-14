# Runtime configuration and verification

The application has separate local and production runtime configuration. Set DEBUG=false in deployed environments and provide a unique secret of at least 50 characters through the deployment secret store. Do not commit secrets. Set ALLOWED_HOSTS to the actual API hosts and CORS_ALLOWED_ORIGINS to the exact HTTPS frontend origins (comma-separated). The same origin list is used for CSRF trusted origins. Local defaults include Vite port 5173.

Run configuration regression tests without installing financial providers or Django:

```sh
cd server
python -m unittest discover -s config_tests -v
```

This validates environment parsing, not end-to-end authentication. Existing session authentication bypasses CSRF enforcement and cookie-based JWT protection needs a coordinated frontend/backend migration before this application should be treated as hardened for production. Deployment settings and existing credentials must be reviewed independently; no live deployment was performed by this change.

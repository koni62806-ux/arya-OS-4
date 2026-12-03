# Arya Control Center

A Persian-first, ChatGPT-style web control panel concept for managing Arya OS development.

## Current status

**UI prototype only.** The page is responsive and includes a local-only chat interaction, project status placeholders, task cards, and shortcut panels. It does not connect to a VPS, GitHub, a model provider, or a build runner. Buttons show explanatory messages only; no server commands are executed.

## Preview

Open `index.html` in a modern browser, or serve this directory with any static web server.

## Planned implementation

1. Add a small authenticated backend service with TLS termination, session protection, CSRF protection, rate limiting, and audit logs.
2. Connect read-only GitHub Actions status and artifact metadata.
3. Add a job queue for allow-listed tasks such as syntax checks and ISO builds.
4. Require explicit owner approval for destructive, privileged, or externally billable actions.
5. Connect an AI provider through server-side environment secrets; never expose API keys in browser code.
6. Add live resource metrics and downloadable, checksum-verified build artifacts.

## Security requirements

- Never expose a raw shell or arbitrary command endpoint to the browser or model.
- Run the worker as an unprivileged dedicated account in a restricted workspace.
- Keep secrets out of Git and browser assets.
- Bind internal services to localhost or a private network; expose the UI only behind HTTPS and authentication.
- Preserve the user's existing Windows installation; USB writing and disk operations require explicit confirmation.

# ADR-0004: Vue 3 SPA frontend with Vite

- **Status:** Accepted
- **Date:** 2026-11-24
- **Decision owners:** Project owner
- **Supersedes:** the no-build-step UI decision in F-016 for the browser sign-in/sign-up surface only

## Context

F-002 provides a real identity API (`/api/v1/auth/register`, `/login`, `/me`). F-016 added a single
dependency-free English HTML page served by FastAPI for the professor demo. The owner then supplied
`E:\talebi\auction-shop-dev.zip` as a UI reference: a React + TypeScript + Vite + Tailwind project
with a component/pages structure, RTL Persian typography, light/dark design tokens, auth forms, a
role guard, and a separate admin panel shell.

`AGENTS.md` already names Vue 3 + TypeScript + Vite + Pinia as the project frontend baseline, and
F-012/F-013 anticipate member/admin panels. The owner chose Vue 3 + TS + Vite for the new work, a
Persian RTL light-only theme, an admin **shell with placeholder pages** (no CRUD yet), and replacing
the F-016 English page at `/login` and `/register`.

Node.js and npm are not currently installed in the development environment, so this decision also
introduces a Node toolchain dependency that must be provisioned before implementation.

## Decision

1. Add a `frontend/` Vue 3 + TypeScript + Vite application as the browser UI for authentication and
   the admin shell. It owns its own `package.json`, `tsconfig*.json`, and `vite.config.ts`.
2. Vite proxies `/api` to the FastAPI server (`http://127.0.0.1:8000`) in development. The SPA uses
   same-origin relative URLs; no CORS change is required.
3. FastAPI remains the API authority. In development it redirects `GET /login` and `GET /register`
   to the Vite dev server; in production it serves the built SPA (`frontend/dist`) for those routes.
   The existing F-016 HTML page is retired from those URLs.
4. Theme: RTL (`dir="rtl"`, `lang="fa"`), formal Persian text, system font stack with Persian
   fallbacks, light theme only. No Vazirmatn package, CDN, dark-mode storage, or new visual asset is
   introduced in this decision.
5. Authentication state lives in a Vue composable/store in memory for the page lifetime. No token
   is written to `localStorage`/`sessionStorage`; the backend's HttpOnly cookies are unchanged.
6. Client-side role guards are UX only. The admin shell is a placeholder and grants no authority;
   real role enforcement stays in the backend (F-003/F-013).
7. Self-registration remains Member-only. Admin accounts are still created offline via the F-002
   bootstrap command; no role selector is rendered.

## Alternatives considered

- **Keep F-016 plain HTML/CSS/JS.** Rejected by the owner: it does not provide the requested
  component structure or admin shell.
- **React + Tailwind, matching the reference zip.** Rejected: it conflicts with the approved
  `AGENTS.md` frontend baseline and would create two frontend stacks.
- **Vue SPA served only by FastAPI with no dev server.** Rejected: it requires a build for every
  UI edit and cannot be hot-reloaded during the demo.

## Consequences

- Node.js/npm must be installed before implementation; this is a blocking dependency for F-017.
- `frontend/dist` and `node_modules` are build artifacts and are never committed.
- F-016's page routes and their integration tests change from `200 HTML` to dev redirects (or
  production SPA HTML). F-016 is superseded as the browser entry point, not deleted from history.
- This feature adds UI structure only. F-012/F-013 still own the real member/librarian/admin
  functionality and the server-side authorization work.
- If a second language or dark theme is later required, a new ADR is needed to revise decision 4.

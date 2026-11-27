# Mu'ayin · مُعاين — frontend (v2)

React 19, Vite, TypeScript and three.js (landing page only, lazy-loaded). Run `npm install` once.

## Screens

| Route | Who | What |
|---|---|---|
| `/` | everyone | 3D landing: point-cloud car assembles, scan, damage pin; 5-scene scroll story; "for insurers" and honest limits |
| `/login` | everyone | sign-in with demo-account quick pick (usernames only; passwords are never shown) |
| `/claims` | both | customer: "Your claims"; insurer: "Claims queue" with status tiles as filters, photo thumbnails |
| `/claims/new` | customer | 3-step wizard (photos with shot guide → vehicle → check), then a real upload-progress inspection screen |
| `/claims/:id` | both | evidence viewer with scan reveal; pin N on the photo = line N of the estimate; insurer decision cards |

Motion rules: the scan only runs while work really happens; reduced-motion users get still screens;
the landing falls back to a still story if WebGL or three.js is unavailable. Review harness:
`/?t=3` freezes the landing at 3 s, `&p=0..1` forces the story position, `?lang=ar|en`.
Screenshots of every screen: `.venv/Scripts/python scripts/ui_shots.py` → `runs/ui_shots/`.

## Run locally

In a PowerShell terminal at the repository root, start the backend with the existing environment:

```powershell
$env:SECRET_KEY = (.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(48))")
$env:DEMO_CUSTOMER_PASSWORD = 'choose-a-local-customer-password'
$env:DEMO_INSURER_PASSWORD = 'choose-a-different-local-insurer-password'
.venv\Scripts\python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

These create `demo_customer` and `demo_insurer` only if the users do not already exist. Use the passwords supplied when those accounts were created; setting a new environment value does not reset an existing password. See `backend/README.md` for backend configuration and model selection.

In a second terminal:

```powershell
cd frontend
npm run dev
```

Open the local URL Vite prints (normally http://localhost:5173). Vite proxies `/api` to `http://127.0.0.1:8000`, including protected photos and PDF downloads. Keep both processes running.

## Features and API

- Form-encoded `POST /api/v1/auth/login`; token held in memory and `sessionStorage`. The actual backend returns the role at login; its JWT contains no role and there is no `/me` route. A token role is supported as a fallback. Backend authorization remains authoritative. Expired/invalid bearer responses clear the session and return to sign-in.
- Customers can list their claims and submit 1–8 JPEG/PNG photos (10 MiB each), with file selection, drag/drop or a mobile camera input. Requests send `photos[]`, `car_class`, `make`, `model`, `year`, `accident_date` and `Idempotency-Key`. Retries of an unchanged form retain the key; editing starts a new submission. Keep the page open to preserve an interrupted submission's retry key; after a reload check the claims list before submitting again.
- Shared results use authenticated blob URLs for photos, with SVG damage polygons in the server's image coordinate system, a colour legend and numbered text descriptions. Estimates show unpriced expert items separately; totals include priced lines only. Demo prices and FakeAssessor output are explicitly labelled.
- Claims without priced lines show “No automatic estimate — sent to expert review” in results and list rows. Mixed estimates retain the range and partial-subtotal note. Optional `needs_expert_confirmation` flags appear as pills while keeping the line price. Estimate rows stack as cards on narrow screens.
- Both languages use Latin digits, JOD amounts with two decimals and `YYYY-MM-DD` dates (creation timestamps use the browser's local calendar date). Original server notes appear together in one collapsed block after the translated notes.
- Insurers can filter claims and approve, reject or send to an expert. Every PATCH includes a required trimmed note (maximum 2,000 characters). Review signals appear as neutral review notes, with original server details available.
- English/Arabic switch changes `lang` and `dir` on the document. UI labels, supported damage and part names, review notes and known assessment warnings use `src/i18n.ts`. Original API details, vehicle names, version identifiers and server-generated PDFs retain their source language. The existing PDF backend does not embed Arabic fonts.

## Checks

```powershell
npm run build
npm run lint
```

`dist/` is the production bundle. For deployment, serve it with SPA fallback to `index.html` and reverse-proxy `/api` to the backend on the same origin. The Vite development proxy is not part of the built bundle; `npm run preview` alone does not configure a production API proxy.

An optional browser smoke check uses an **already installed** Playwright module and system Chrome, with a mocked API (no backend writes):

```powershell
$env:CLAIMS_PLAYWRIGHT_MODULE = 'absolute/path/to/existing/node_modules/playwright'
node scripts/smoke.cjs
```

Start Vite first. Set `CLAIMS_FRONTEND_URL` if its URL differs from `http://127.0.0.1:5173`. The script does not install packages or browsers. It covers incorrect credentials, session refresh and expiry, file count/type validation, multipart fields, unchanged retry keys, bearer-protected photos/PDF, overlays, priced/mixed/unpriced/empty estimates, confirmation pills, consolidated server notes, Latin digits/dates, Arabic RTL, mobile table overflow, and all three insurer decisions. Screenshots are saved under ignored `frontend/output/playwright/`.

`scripts/live-smoke.cjs` is an additional integration check against a **disposable** backend. It creates a claim and approves it. Set `CLAIMS_SMOKE_CUSTOMER`, `CLAIMS_SMOKE_INSURER`, and `CLAIMS_SMOKE_PASSWORD` for disposable accounts, plus `CLAIMS_PLAYWRIGHT_MODULE`. Its default backend is `http://127.0.0.1:8019` (override with `CLAIMS_SMOKE_API`); browser requests are forwarded to that isolated backend, leaving the normal Vite proxy unchanged. Configure the backend's `DATABASE_URL` and `STORAGE_DIR` inside `frontend/output/` before running it. Run `node scripts/live-smoke.cjs`. It verifies a real photo upload, returned polygons, authenticated image loading, a PDF header and an approval persisted after reload. This was verified with the default FakeAssessor, not trained model weights.

## v1 limits

Assessment processing is synchronous; the form stays disabled while awaiting the API. Tokens persist only for the browser tab session. The backend merges repeated part labels across photos by worst severity; vehicle side identity is unresolved. Polygon contours follow the backend's simplified contour output. These estimates require human review and are not repair quotations.

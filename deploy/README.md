# Deploying Mu'ayin

**Live (Modal):** https://dyiaalqaisi99--muayin.us-east.modal.run — sign-in required.

| What | Where |
|---|---|
| Web app + API + models | Modal app `muayin`, workspace `dyiaalqaisi99` (`deploy/modal_app.py`) |
| Claims and photos | Modal Volume `muayin-storage` |
| Model files | baked into the private Modal image; also in the PRIVATE HF repo `Dyia-Alqaisi/car-damage-models` |
| Demo passwords | `deploy/.space_credentials.json` (local, gitignored) — `demo_customer`, `demo_insurer` |

Redeploy after changes (Git Bash):

```bash
npm --prefix frontend run build
MSYS_NO_PATHCONV=1 PYTHONUTF8=1 .venv/Scripts/modal deploy deploy/modal_app.py
```

Cost: scales to zero when idle (no charge); CPU container while in use (cents per hour).
The first visit after ~5 idle minutes takes about 30-60 s while the server wakes up.

Hugging Face Space (`deploy/build_space.py`, `Dockerfile`) is kept ready but not live: Docker Spaces now need HF PRO.

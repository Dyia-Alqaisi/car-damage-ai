"""Capture everything the demo video needs from the LIVE Mu'ayin app.

- creates the Ford claim through the real UI (customer) and the VW claim through the API
- saves the real model output (polygons, estimate) as JSON -> public/data/
- screenshots every screen at 2x (crisp zooms) + element boxes for the animated cursor -> public/shots/
- renders the landing's 3D assembly frame by frame with the ?t= harness -> public/landing/
Sign-in uses deploy/.space_credentials.json inside this script; nothing secret is printed or saved.

    ..\\.venv\\Scripts\\python capture.py [--skip-landing]
"""
import argparse
import json
import shutil
import uuid
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PUB = Path(__file__).resolve().parent / "public"
BASE = "https://dyiaalqaisi99--muayin.us-east.modal.run"
TEST = ROOT.parent / "test_images"
FORD = [TEST / "2018 FORD FUSION TITANIUMPLATINUM" / n for n in
        ["dc1b40c24b5c484b90b0869ea0493e28_ful.jpg", "24ccba32c4094e72afa3044fb9831e4e_ful.jpg", "542ab883e41f4ed98ad8e00410d193bf_ful.jpg"]]
VW = [TEST / "2024 Volkswagen Taos, SE" / n for n in
      ["99023b2f242045da80c58b2d9d27d95f_hrs.jpg", "d9e4b620c78d426a90a5683fc8324b45_hrs.jpg"]]
CRED = json.loads((ROOT / "deploy/.space_credentials.json").read_text())
W, H = 1920, 1080
boxes: dict[str, dict] = {}


def box(page, name, selector):
    el = page.locator(selector).first
    el.scroll_into_view_if_needed()
    b = el.bounding_box()
    boxes[name] = {"x": b["x"], "y": b["y"], "w": b["width"], "h": b["height"]}


def shot(page, name, full=False):
    page.wait_for_timeout(600)
    page.screenshot(path=str(PUB / "shots" / f"{name}.png"), full_page=full)
    boxes.setdefault("_scroll", {})[name] = page.evaluate("window.scrollY")
    print("shot", name)


def login(page, user):
    page.goto(f"{BASE}/login")
    page.fill("input[name=username]", user)
    page.fill("input[name=password]", CRED[user])
    page.click("button[type=submit]")
    page.wait_for_url("**/claims**", timeout=60000)


def api_token(user):
    r = requests.post(f"{BASE}/api/v1/auth/login", data={"username": user, "password": CRED[user]}, timeout=180)
    r.raise_for_status()
    return r.json()["access_token"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-landing", action="store_true")
    a = ap.parse_args()
    for d in ["shots", "data", "photos", "landing"]:
        (PUB / d).mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(FORD):
        shutil.copy2(p, PUB / "photos" / f"ford{i + 1}.jpg")
    for i, p in enumerate(VW):
        shutil.copy2(p, PUB / "photos" / f"vw{i + 1}.jpg")

    requests.get(f"{BASE}/api/v1/health", timeout=180)  # wake the server

    # VW claim through the API (its screens are captured later)
    tok = api_token("demo_customer")
    files = [("photos[]", (p.name, open(p, "rb"), "image/jpeg")) for p in VW]
    r = requests.post(f"{BASE}/api/v1/claims", headers={"Authorization": f"Bearer {tok}", "Idempotency-Key": str(uuid.uuid4())},
                      data={"car_class": "suv", "make": "Volkswagen", "model": "Taos", "year": 2024, "accident_date": "2026-11-21"},
                      files=files, timeout=300)
    r.raise_for_status()
    vw = r.json()
    (PUB / "data" / "vw.json").write_text(json.dumps(vw, indent=1))
    print("VW claim", vw["id"][:8], [len(p["damages"]) for p in vw["photos"]])

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", args=["--use-angle=d3d11", "--enable-unsafe-swiftshader"])

        if not a.skip_landing:
            ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
            ctx.add_init_script("try{localStorage.setItem('muayin.language','en')}catch(e){}")
            pg = ctx.new_page()
            for f in range(0, 96):
                pg.goto(f"{BASE}/?t={f / 30:.4f}")
                pg.wait_for_selector("#gl")
                pg.wait_for_timeout(350 if f else 2500)
                pg.screenshot(path=str(PUB / "landing" / f"f{f:03d}.png"))
            print("landing frames done")
            ctx.close()

        # ---- customer, English ----
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        ctx.add_init_script("try{localStorage.setItem('muayin.language','en')}catch(e){}")
        pg = ctx.new_page()
        login(pg, "demo_customer")
        pg.goto(f"{BASE}/claims/new")
        pg.wait_for_selector(".drop")
        shot(pg, "c1_step1"); box(pg, "c1_choose", ".drop .filebtn")
        pg.set_input_files(".drop input[multiple]", [str(p) for p in FORD]); pg.wait_for_timeout(800)
        shot(pg, "c2_photos"); box(pg, "c2_next", ".wiz-actions .btn.primary")
        pg.click(".wiz-actions .btn.primary")
        pg.click("label.choice:has(input[value=mid])")
        pg.fill("input[name=make]", "Ford"); pg.fill("input[name=model]", "Fusion")
        pg.fill("input[name=year]", "2018"); pg.fill("input[name=accident_date]", "2026-11-20")
        shot(pg, "c3_vehicle"); box(pg, "c3_next", ".wiz-actions .btn.primary")
        pg.click(".wiz-actions .btn.primary")
        shot(pg, "c4_check"); box(pg, "c4_submit", ".wiz-actions .btn.primary")
        pg.click(".wiz-actions .btn.primary")
        pg.wait_for_selector(".assess"); pg.wait_for_timeout(150)
        pg.screenshot(path=str(PUB / "shots" / "c5_assessing.png")); print("shot c5_assessing")
        pg.wait_for_url("**/claims/*-*", timeout=300000)
        pg.wait_for_selector(".stage img", timeout=60000); pg.wait_for_timeout(3500)
        ford_id = pg.url.rstrip("/").split("/")[-1]
        shot(pg, "c6_result"); box(pg, "c6_stage", ".stage"); box(pg, "c6_lines", ".lines")
        for i in range(min(3, pg.locator(".lines li").count())):
            box(pg, f"c6_line{i + 1}", f"#line-{i}")
            pg.click(f"#line-{i} button"); pg.wait_for_timeout(500)
            pg.evaluate("window.scrollTo(0,0)")
            shot(pg, f"c7_sel{i + 1}")
        box(pg, "c6_stage", ".stage")
        tokc = api_token("demo_customer")
        ford = requests.get(f"{BASE}/api/v1/claims/{ford_id}", headers={"Authorization": f"Bearer {tokc}"}, timeout=120).json()
        (PUB / "data" / "ford.json").write_text(json.dumps(ford, indent=1))
        print("Ford claim", ford_id[:8], [len(p["damages"]) for p in ford["photos"]], "lines", len(ford["estimate"]["lines"]))
        ctx.close()

        # ---- insurer, English: queue -> Ford -> enlarge -> refer with note ----
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        ctx.add_init_script("try{localStorage.setItem('muayin.language','en')}catch(e){}")
        pg = ctx.new_page()
        login(pg, "demo_insurer")
        pg.wait_for_selector(".row"); shot(pg, "i1_queue"); box(pg, "i1_row", f".row:has(a[href$='{ford_id}'])")
        pg.goto(f"{BASE}/claims/{ford_id}"); pg.wait_for_selector(".stage img"); pg.wait_for_timeout(1500)
        shot(pg, "i2_claim"); box(pg, "i2_enlarge", ".viewer-foot button:last-child")
        pg.click(".viewer-foot button:last-child"); shot(pg, "i3_enlarged"); pg.keyboard.press("Escape")
        pg.locator(".decision").scroll_into_view_if_needed()
        pg.click("label.choice.expert_review")
        pg.fill(".decision textarea", "Front-end impact: the radiator support and structure may be damaged behind the bumper. Sending an assessor to inspect before any repair estimate is accepted.")
        pg.wait_for_timeout(300)
        shot(pg, "i4_decision"); box(pg, "i4_submit", ".decision button[type=submit]"); box(pg, "i4_choice", "label.choice.expert_review")
        pg.click(".decision button[type=submit]"); pg.wait_for_timeout(2500)
        pg.evaluate("window.scrollTo(0,0)"); shot(pg, "i5_recorded")
        ctx.close()

        # ---- insurer, Arabic: VW (door missed) -> refer ----
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        ctx.add_init_script("try{localStorage.setItem('muayin.language','ar')}catch(e){}")
        pg = ctx.new_page()
        login(pg, "demo_insurer")
        pg.goto(f"{BASE}/claims/{vw['id']}"); pg.wait_for_selector(".stage img"); pg.wait_for_timeout(1500)
        shot(pg, "a1_claim")
        if pg.locator(".thumbs button").count() > 1:
            pg.click(".thumbs button >> nth=1"); pg.wait_for_timeout(1200)
        shot(pg, "a2_door")
        pg.locator(".decision").scroll_into_view_if_needed()
        pg.click("label.choice.expert_review")
        pg.fill(".decision textarea", "الباب الخلفي الأيسر منثنٍ ولم يحدده النموذج. نرسل خبيراً للمعاينة.")
        pg.wait_for_timeout(300); shot(pg, "a3_decision")
        pg.click(".decision button[type=submit]"); pg.wait_for_timeout(2500)
        pg.evaluate("window.scrollTo(0,0)"); shot(pg, "a4_recorded")
        ctx.close()
        browser.close()

    (PUB / "data" / "boxes.json").write_text(json.dumps(boxes, indent=1))
    print("done")


if __name__ == "__main__":
    main()

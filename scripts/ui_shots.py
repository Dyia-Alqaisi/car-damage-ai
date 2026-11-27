"""Screenshot every Mu'ayin screen (EN/AR, desktop/phone) for design review and the demo video.

Signs in through the real login form with the local test accounts in
backend/storage/dev_credentials.json (never printed). Needs the dev backend (port 8000)
and the Vite dev server (port 5174) running. Output: runs/ui_shots/*.png (gitignored).

    .venv/Scripts/python scripts/ui_shots.py [--only landing,customer,insurer]
"""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "ui_shots"
BASE = "http://localhost:5174"
SIZES = {"desk": (1440, 900), "phone": (390, 844)}


def login(page, user: str, password: str) -> None:
    page.goto(f"{BASE}/login")
    page.fill("input[name=username]", user)
    page.fill("input[name=password]", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/claims**", timeout=15000)


def shot(page, name: str, full: bool = False) -> None:
    page.wait_for_timeout(700)
    page.screenshot(path=str(OUT / f"{name}.png"), full_page=full)
    print("saved", name)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="landing,customer,insurer")
    ap.add_argument("--sizes", default="desk,phone")
    ap.add_argument("--langs", default="en,ar")
    ap.add_argument("--live", action="store_true", help="test the deployed Modal app with deploy/.space_credentials.json")
    a = ap.parse_args()
    global BASE
    if a.live:
        BASE = "https://dyiaalqaisi99--muayin.us-east.modal.run"
    only = set(a.only.split(","))
    creds = json.loads((ROOT / ("deploy/.space_credentials.json" if a.live else "backend/storage/dev_credentials.json")).read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    photo = sorted((ROOT / "data/raw/carparts-seg/images/test").glob("*.jpg"))[30]
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", args=["--use-angle=d3d11", "--enable-unsafe-swiftshader"])
        for size in a.sizes.split(","):
            w, h = SIZES[size]
            for lang in a.langs.split(","):
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
                ctx.add_init_script(f"try{{localStorage.setItem('muayin.language','{lang}')}}catch(e){{}}")
                page = ctx.new_page()
                tag = f"{size}_{lang}"
                if "landing" in only:
                    page.goto(f"{BASE}/?t=3"); page.wait_for_timeout(2500); shot(page, f"{tag}_01_hero")
                    for i, pr in enumerate([0.1, 0.3, 0.5, 0.7, 0.9]):
                        page.goto(f"{BASE}/?t=6&p={pr}"); page.wait_for_timeout(2200); shot(page, f"{tag}_02_story{i + 1}")
                    page.goto(f"{BASE}/?t=3"); page.wait_for_timeout(1500)
                    page.evaluate("document.getElementById('insurers').scrollIntoView()"); shot(page, f"{tag}_03_insurers")
                    page.goto(f"{BASE}/login"); shot(page, f"{tag}_04_login")
                if "customer" in only:
                    login(page, "demo_customer", creds["demo_customer"])
                    page.wait_for_selector(".row, .empty", timeout=15000); shot(page, f"{tag}_10_claims")
                    page.goto(f"{BASE}/claims/new"); shot(page, f"{tag}_11_new_step1")
                    page.set_input_files(".drop input[multiple]", [str(photo)]); page.wait_for_timeout(500); shot(page, f"{tag}_12_new_photos")
                    page.click(".wiz-actions .btn.primary")
                    page.fill("input[name=make]", "Toyota"); page.fill("input[name=model]", "Corolla")
                    page.fill("input[name=year]", "2019"); page.fill("input[name=accident_date]", "2026-11-20")
                    shot(page, f"{tag}_13_new_step2")
                    page.click(".wiz-actions .btn.primary"); shot(page, f"{tag}_14_new_step3")
                    page.click(".wiz-actions .btn.primary"); page.wait_for_timeout(250); shot(page, f"{tag}_15_assessing")
                    page.wait_for_url("**/claims/*-*", timeout=180000)
                    page.wait_for_selector(".stage img", timeout=20000); page.wait_for_timeout(1000); shot(page, f"{tag}_16_result_reveal")
                    page.wait_for_timeout(2500); shot(page, f"{tag}_17_result", full=True)
                    page.click("header .linkbtn"); page.wait_for_function("location.pathname === '/'")
                if "insurer" in only:
                    login(page, "demo_insurer", creds["demo_insurer"])
                    page.wait_for_selector(".row", timeout=15000); shot(page, f"{tag}_20_queue")
                    page.click(".row h3 a"); page.wait_for_selector(".stage img", timeout=20000)
                    page.wait_for_timeout(3000); shot(page, f"{tag}_21_review", full=True)
                    page.click(".viewer-foot button:last-child"); shot(page, f"{tag}_22_enlarged"); page.keyboard.press("Escape")
                    page.click("header .linkbtn"); page.wait_for_function("location.pathname === '/'")
                ctx.close()
        browser.close()


if __name__ == "__main__":
    main()

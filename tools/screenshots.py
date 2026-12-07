"""Скриншоты офлайн-сборки для проверки глазами после правок.

Запуск из корня проекта (сначала npm run build):  python tools/screenshots.py
Снимает главные экраны в светлой и тёмной теме на экране телефона (390×844) и кладёт
PNG в tools/screenshots/. Если на каком-то экране упала ошибка JavaScript — печатает её
и завершается с кодом 1, так что поломку видно сразу.
Нужен Playwright: pip install playwright && python -m playwright install chromium
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "dist" / "index.html").as_uri()
OUT = ROOT / "tools" / "screenshots"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                      color_scheme=scheme, has_touch=True)
            page = ctx.new_page()
            page.on("pageerror", lambda e, s=scheme: errors.append(f"[{s}] {e}"))
            page.goto(PAGE)
            page.wait_for_selector(".app-bottom-nav")

            def shot(name: str) -> None:
                page.wait_for_timeout(450)
                page.screenshot(path=str(OUT / f"{scheme}-{name}.png"))

            shot("1-уроки")
            for tab, name in (("3", "3-словарь"), ("4", "4-настройки")):
                page.click(f"#tab-{tab}")
                shot(name)
            page.click("#tab-1")
            page.locator(".app-panel-body button, .app-panel-body [role=button]").first.click()
            page.wait_for_selector(".app-lesson-overlay.is-open")
            page.wait_for_timeout(800)
            shot("5-карточка")
            ctx.close()
        browser.close()

    print(f"Скриншоты: {OUT}")
    for e in errors:
        print("ОШИБКА:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

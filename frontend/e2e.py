"""Run from project root against the local production build."""

import os
import shutil

from playwright.sync_api import expect, sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path=shutil.which("chromium"), args=["--no-sandbox"]
    )
    page = b.new_page(viewport={"width": 1440, "height": 960})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(
        os.getenv("VERITAS_URL", "http://localhost:3000"), wait_until="networkidle"
    )

    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    page.screenshot(path="docs/workspace.png", full_page=True)
    page.locator("input").set_input_files(
        dict(name="bad.jpg", mimeType="image/jpeg", buffer=b"bad")
    )
    expect(page.get_by_role("alert")).to_be_visible()
    page.locator("input").set_input_files("samples/valley.webp")
    button("Analyze image").click()
    expect(button("Analyzing…")).to_be_disabled()
    page.set_default_timeout(12500)
    main = page.locator("main")
    expect(main.get_by_text("Inconclusive", exact=True)).to_be_visible()
    page.screenshot(path="docs/report.png", full_page=True)
    for name in ["Export JSON", "CSV"]:
        with page.expect_download() as d:
            button(name).click()
        assert d.value.path().stat().st_size > 1000
    if os.getenv("PDF_PATH"):
        page.pdf(
            path=os.environ["PDF_PATH"],
            prefer_css_page_size=True,
            print_background=True,
        )
    button("Save report").click()
    expect(page.get_by_text("Report saved on this browser.")).to_be_visible()
    button("Forensics").click()
    assert main.locator("img").count() >= 9
    button("Regions").click()
    main.locator(".stage").click()
    main.locator("select").select_option(index=1)
    page.screenshot(path="docs/regions.png", full_page=True)
    button("File & provenance").click()
    expect(main.get_by_text("File integrity")).to_be_visible()
    button("Compare").click()
    main.locator("select").select_option("Crop")
    button("Run comparison").click()
    expect(main.get_by_text("ViT change", exact=False)).to_be_visible()
    page.screenshot(path="docs/comparison.png", full_page=True)
    main.locator("select").select_option("Compare")
    main.locator("input[type=file]").set_input_files("samples/coffee.png")
    expect(main.get_by_text("PNG ·", exact=False)).to_be_visible()
    page.reload()
    button("History").click()
    button("Open report").click()
    expect(main.get_by_text("Saved report", exact=False)).to_be_visible()
    button("History").click()
    page.once("dialog", lambda dialog: dialog.accept())
    button("Delete").click()
    expect(main.get_by_text("No saved investigations.")).to_be_visible()
    button("Research").click()
    page.get_by_label("Baseline").select_option("joint")
    page.get_by_label("Condition").select_option("Matched")
    expect(page.locator(".plot")).to_have_count(4)
    page.screenshot(path="docs/research.png", full_page=True)
    page.set_viewport_size({"width": 390, "height": 844})
    for name in (
        "Settings",
        "History",
        "Methodology",
        "Analysis",
        "Research",
        "Analysis",
    ):
        button(name).click()
        page.wait_for_timeout(220)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), name
    button("View all samples").click()
    button("Talking avocado").click()
    expect(button("Analyze image")).to_be_visible()
    main.locator("select").first.select_option("none")
    button("Analyze image").click()
    expect(main.get_by_text("Inconclusive", exact=True)).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors, errors
    print("Browser checks passed")

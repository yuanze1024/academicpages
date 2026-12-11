from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]


def build_site(output: Path) -> BeautifulSoup:
    subprocess.run(
        [sys.executable, str(ROOT / "site.py"), "build", "--output", str(output)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return BeautifulSoup((output / "index.html").read_text(encoding="utf-8"), "html.parser")


def test_build_renders_single_page_content(tmp_path: Path) -> None:
    output = tmp_path / "dist"
    soup = build_site(output)

    assert soup.select_one("h1").get_text(" ", strip=True) == "Yuan Ze (袁泽)"
    assert [section.get("id") for section in soup.select("main > section")] == [
        "top",
        "research",
        "publications",
        "collaborations",
        "background",
        "contact",
    ]
    assert [item.get("id") for item in soup.select("article.publication")] == [
        "publication-shaderagent",
        "publication-seqtex",
        "publication-texgen",
    ]
    assert "yz-_-1998" in soup.get_text(" ", strip=True)
    intro = soup.select_one("#top")
    assert [img.get("class") for img in intro.select("img")] == [["portrait"]]
    assert "ShaderAgent" not in intro.get_text(" ", strip=True)
    assert [a.get_text(strip=True) for a in intro.select(".contact-actions a")][:2] == ["Email", "Google Scholar"]
    for selector in (".tagline", ".bio strong", "#research"):
        word = soup.select_one(f"{selector} .colorful-word")
        assert word["aria-label"] == word.get_text() == "colorful"
        assert [letter.string for letter in word.select("span")] == list("colorful")
    assert not soup.body.find_all(string=re.compile(r"\bcolorful\b", re.I))
    assert soup.select_one(".approach .focus-label").get_text(strip=True) == "Approach"
    assert soup.select_one("#approach-title").get_text(strip=True) == "Transferring Pretrained Knowledge"
    assert soup.select_one(".approach p:last-child").string == "I’m interested in how knowledge learned during pretraining can transfer across tasks and domains."
    projects = soup.select("#collaborations article")
    assert [
        (entry.h3.get_text(strip=True), entry.select_one(".collaboration-role").string, entry.select_one(".collaboration-topic").string)
        for entry in projects
    ] == [
        ("EdenLive: Real-Time Generative Rendering from Any Visual Reference", "Contributor", "Video Generation"),
        ("LaFiTe: A Generative Latent Field for 3D Native Texturing", "Co-author", "3D Texture Generation"),
        ("UltraTex: Unleashing 2K Multi-View Diffusion for 3D Texturing", "Co-author", "3D Texture Generation"),
        ("ArtiMo: Agent-Driven Articulated Mesh Animation", "Co-author", "Agent"),
    ]
    assert all(entry.img["alt"] and entry.select_one(".collaboration-summary").get_text(strip=True) for entry in projects)
    assert [title.string for title in soup.select(".personal-note em")] == ["Legal High", "Hanzawa Naoki"]
    assert soup.select_one(".bio a[href='https://xjqi.github.io/']")
    assert soup.select_one(".bio a[href='https://scse.buaa.edu.cn/info/1387/10322.htm']")
    # PDFs must be hosted elsewhere, not committed into this repo.
    assert not soup.select(
        'a[href$=".pdf"]:not([href*="arxiv"]):not([href*="github.com"][href*="/releases/"])'
    )


def test_generated_assets_and_internal_links_exist(tmp_path: Path) -> None:
    output = tmp_path / "dist"
    soup = build_site(output)

    for element in soup.select("[src], link[href], script[src]"):
        reference = element.get("src") or element.get("href")
        if not reference or not reference.startswith("/"):
            continue
        assert (output / reference.lstrip("/")).is_file(), reference

    ids = {element.get("id") for element in soup.select("[id]")}
    for anchor in soup.select('a[href^="#"]'):
        assert anchor["href"][1:] in ids


def test_output_has_no_legacy_routes(tmp_path: Path) -> None:
    output = tmp_path / "dist"
    build_site(output)

    assert not (output / "cv").exists()
    assert not (output / "publications").exists()
    assert not (output / "publication").exists()
    assert (output / "CNAME").read_text(encoding="utf-8").strip() == "yuanze.me"


def test_build_removes_stale_output(tmp_path: Path) -> None:
    output = tmp_path / "dist"
    stale = output / "cv" / "index.html"
    stale.parent.mkdir(parents=True)
    stale.write_text("legacy", encoding="utf-8")

    build_site(output)

    assert not stale.exists()

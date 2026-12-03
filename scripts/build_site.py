#!/usr/bin/env python3
"""Assemble the production static site bundle (dist/site) for Cloudflare Workers Assets.

Structure:
  /                 -> Ultra Remote Homepage (apps/homepage)
  /web/             -> Ultra Remote Web Client (apps/web)
  /version.json     -> Client version manifest
  /LICENSE          -> GNU GPL v3.0 license
  /README_VI.md     -> Vietnamese documentation
  /_headers         -> Cloudflare security & caching headers
"""
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "dist/site"


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Copy Homepage to root
    shutil.copytree(ROOT / "apps/homepage", OUT, dirs_exist_ok=True)

    # 2. Copy Web Client to /web/
    web_out = OUT / "web"
    shutil.copytree(
        ROOT / "apps/web",
        web_out,
        ignore=shutil.ignore_patterns("tests", "scripts", "docs", "README*.md", ".gitignore", "CNAME", "robots.txt", "sitemap.xml"),
    )

    # 3. Rewrite relative links cleanly for production site root
    home_html = (OUT / "index.html").read_text(encoding="utf-8")
    home_html = home_html.replace("../web/index.html", "/web/")
    home_html = home_html.replace("../../README_VI.md", "/README_VI.md")
    home_html = home_html.replace("../../LICENSE", "/LICENSE")
    (OUT / "index.html").write_text(home_html, encoding="utf-8")

    home_js = (OUT / "app.js").read_text(encoding="utf-8")
    home_js = home_js.replace("../web/index.html?id=", "/web/?id=")
    (OUT / "app.js").write_text(home_js, encoding="utf-8")

    web_html = (web_out / "index.html").read_text(encoding="utf-8")
    web_html = web_html.replace("../homepage/index.html", "/")
    (web_out / "index.html").write_text(web_html, encoding="utf-8")

    # 4. Generate /version.json for Desktop/Mobile update checks
    version_manifest = {
        "version": "1.7.8",
        "releaseDate": "2026-12-03",
        "releaseNotes": {
            "vi": [
                "Phiên bản Ultra Remote đầu tiên hỗ trợ đầy đủ Tiếng Việt trên toàn bộ nền tảng.",
                "Tích hợp máy chủ mặc định api.ultraremote.app và tối ưu giao diện Desktop & Web Client.",
            ],
            "en": [
                "Initial Ultra Remote release with full Vietnamese localization across all platforms.",
                "Configured default signaling server api.ultraremote.app and refined Desktop & Web UI.",
            ],
        },
        "downloads": {
            "website": "https://ultraremote.app/",
            "windows_installer": "https://ultraremote.app/downloads/ultra-remote-win-x64-v1.7.8.exe",
            "windows_portable": "https://ultraremote.app/downloads/ultra-remote-win-x64-portable-v1.7.8.zip",
            "linux_arm64": "https://ultraremote.app/downloads/ultra-remote-linux-arm64-v1.7.8.deb",
            "ios_unsigned": "https://ultraremote.app/downloads/ultra-remote-ios-arm64-unsigned-v1.7.8.zip",
            "releases": "https://github.com/nguyenlanh282/ultraremote/releases",
        },
    }
    (OUT / "version.json").write_text(json.dumps(version_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 5. Copy public license & Vietnamese README
    shutil.copy2(ROOT / "LICENSE", OUT / "LICENSE")
    shutil.copy2(ROOT / "README_VI.md", OUT / "README_VI.md")

    # 6. Robots, sitemap & Cloudflare _headers
    (OUT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://ultraremote.app/sitemap.xml\n",
        encoding="utf-8",
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url><loc>https://ultraremote.app/</loc></url>\n"
        "  <url><loc>https://ultraremote.app/web/</loc></url>\n"
        "</urlset>\n",
        encoding="utf-8",
    )
    (OUT / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  X-Frame-Options: SAMEORIGIN\n"
        "\n"
        "/assets/*\n"
        "  Cache-Control: public, max-age=31536000, immutable\n"
        "\n"
        "/version.json\n"
        "  Cache-Control: public, max-age=300\n"
        "  Access-Control-Allow-Origin: *\n"
        "\n"
        "/web/file_download_sw.js\n"
        "  Service-Worker-Allowed: /web/\n"
        "  Cache-Control: no-cache\n",
        encoding="utf-8",
    )

    total_files = sum(1 for p in OUT.rglob("*") if p.is_file())
    print(f"Built Cloudflare site bundle at {OUT} ({total_files} files)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Update Ultra Remote domain, API server host, GitHub repo, or bundle ID across all platforms.

Example:
  python3 scripts/configure_brand.py \\
      --domain myremote.vn \\
      --api-host api.myremote.vn \\
      --repo myorg/ultra-remote \\
      --bundle-prefix vn.myorg.remote
"""
import argparse
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]

TARGET_FILES = [
    "apps/desktop/src/config_center/config_center.h",
    "apps/desktop/src/gui/runtime/runtime_state.h",
    "apps/desktop/src/gui/application/gui_application.cpp",
    "apps/desktop/src/gui/ui/main_window.slint",
    "apps/desktop/src/gui/ui/about_panel.slint",
    "apps/desktop/src/updater/update_core.cpp",
    "apps/desktop/src/version_checker/version_checker.cpp",
    "apps/desktop/src/version_checker/linux_update_download.cpp",
    "apps/desktop/scripts/windows/nsis_script.nsi",
    "apps/desktop/scripts/linux/package_deb.sh",
    "apps/desktop/scripts/macos/pkg_arm64.sh",
    "apps/desktop/scripts/macos/pkg_x64.sh",
    "apps/desktop/scripts/macos/bundle_microphone.sh",
    "apps/desktop/scripts/macos/tcc_migration_preinstall.sh",
    "apps/desktop/resources/macos/CrossDeskMicrophone-Info.plist",
    "apps/desktop/src/platform/macos/virtual_microphone/crossdesk_microphone.cpp",
    "apps/desktop/src/platform/macos/gui/runtime/mac_permission_runtime.mm",
    "apps/desktop/src/platform/macos/gui/runtime/mac_permission_migration.mm",
    "apps/desktop/xmake/rules/about_resources.lua",
    "libs/controller/include/controller_session.h",
    "apps/android/app/build.gradle",
    "apps/android/app/src/main/java/cn/crossdesk/mobile/MainActivity.java",
    "apps/android/app/src/main/java/cn/crossdesk/mobile/AboutPages.java",
    "apps/android/app/src/main/java/cn/crossdesk/mobile/RemoteVersionCheck.java",
    "apps/android/scripts/generate_notices.py",
    "apps/ios/CrossDeskMobile.xcodeproj/project.pbxproj",
    "apps/ios/CrossDeskMobile/RemoteSessionModel.swift",
    "apps/ios/scripts/prepare_source_metadata.py",
    "apps/harmony/AppScope/app.json5",
    "apps/harmony/entry/src/main/ets/mobile/MobileController.ets",
    "apps/harmony/entry/src/main/ets/mobile/MobilePlatform.ets",
    "apps/harmony/entry/src/main/ets/pages/Mobile.ets",
    "apps/harmony/scripts/generate_mobile_resources.py",
    "apps/harmony/scripts/build_desktop.py",
    "apps/cli/package.json",
    "apps/mcp/package.json",
    "apps/mcp/src/store.ts",
    "apps/mcp/ui/viewer.ts",
    "apps/web/index.html",
    "apps/web/web_client.js",
    "apps/web/CNAME",
    "apps/web/robots.txt",
    "apps/web/sitemap.xml",
    "README.md",
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old-domain", default="ultraremote.app", help="Current base domain to replace (default: ultraremote.com)")
    parser.add_argument("--domain", help="New base domain (e.g. myremote.vn)")
    parser.add_argument("--old-api-host", help="Current API host (defaults to api.<old-domain>)")
    parser.add_argument("--api-host", help="New signaling/TURN host or IP (defaults to api.<domain>)")
    parser.add_argument("--old-repo", default="ultraremote/ultra-remote", help="Current GitHub owner/repo")
    parser.add_argument("--repo", help="New GitHub owner/repo (e.g. myuser/ultra-remote)")
    parser.add_argument("--old-bundle-prefix", default="app.ultraremote", help="Current bundle ID prefix")
    parser.add_argument("--bundle-prefix", help="New bundle ID prefix (e.g. vn.mycompany.remote)")
    args = parser.parse_args()

    replacements: list[tuple[str, str]] = []
    old_api = args.old_api_host or f"api.{args.old_domain}"
    if args.api_host:
        replacements.append((old_api, args.api_host))
    elif args.domain:
        replacements.append((old_api, f"api.{args.domain}"))

    if args.domain:
        replacements.append((args.old_domain, args.domain))
    if args.repo:
        replacements.append((args.old_repo, args.repo))
    if args.bundle_prefix:
        replacements.append((args.old_bundle_prefix, args.bundle_prefix))

    if not replacements:
        parser.error("Provide at least one of --domain, --api-host, --repo, or --bundle-prefix")

    changed = 0
    for rel in TARGET_FILES:
        path = ROOT / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        updated = text
        for old, new in replacements:
            updated = updated.replace(old, new)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed += 1
            print(f"Updated {rel}")

    print(f"Done. Updated {changed} files.")


if __name__ == "__main__":
    main()

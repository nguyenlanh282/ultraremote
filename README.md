<div align="center">
  <img src="docs/images/ultra-remote-banner.svg" width="440" alt="Ultra Remote" />
  <p><strong>Ultra Remote</strong> — Phần mềm điều khiển máy tính từ xa đa nền tảng, nhẹ, hỗ trợ Desktop, Mobile, Web Client, CLI, AI MCP và máy chủ tự host.</p>
  <p>A lightweight, cross-platform remote desktop suite for Desktop, Mobile, Web, CLI, and MCP with self-hosted signaling &amp; TURN server.</p>
</div>

## Cấu trúc Monorepo

| Thư mục | Mô tả |
| --- | --- |
| `apps/desktop` | Ứng dụng Desktop (C++ + Slint UI) cho Windows, macOS, Linux |
| `apps/android` | Ứng dụng Android (`app.ultraremote.mobile`) |
| `apps/ios` | Ứng dụng iOS (`app.ultraremote.mobile`) |
| `apps/harmony` | Ứng dụng HarmonyOS (`app.ultraremote.app`) |
| `apps/web` | Web Client tĩnh (HTML/JS WebRTC, giao diện tiếng Việt) |
| `apps/cli` | Terminal CLI (`@ultraremote/cli`) |
| `apps/mcp` | MCP Server cho AI Agent (`@ultraremote/mcp`) |
| `server` | Máy chủ Signaling + Coturn tự host bằng Docker Compose |
| `localization` | Kho ngôn ngữ tập trung (13 ngôn ngữ, bao gồm **Tiếng Việt `vi`**) |
| `scripts` | Công cụ đổi domain/thương hiệu & tạo bộ icon đa nền tảng |

## Tùy chỉnh nhanh Domain / Server / Thương hiệu

Khi bạn đã có domain hoặc IP VPS riêng, chỉ cần chạy **1 lệnh duy nhất** để cập nhật đồng bộ toàn bộ Desktop, Mobile, Web, CLI và MCP:

```bash
python3 scripts/configure_brand.py \
  --domain yourdomain.com \
  --api-host api.yourdomain.com \
  --repo your-github-user/ultra-remote \
  --bundle-prefix com.yourdomain.remote
```

Để thay toàn bộ bộ icon (macOS `.icns`, Windows `.ico`, Linux, Android, iOS, HarmonyOS, Web, MCP) từ ảnh logo `1024x1024` PNG của bạn:

```bash
python3 scripts/generate_brand_assets.py --source /path/to/your-logo-1024.png
```

Để chỉnh sửa bản dịch tiếng Việt hoặc ngôn ngữ khác, sửa `localization/catalog.json` rồi chạy:

```bash
python3 localization/generate.py
python3 localization/generate.py --check
```

## Tự triển khai Server (Docker Compose)

1. Vào thư mục `server/`, tạo file `.env` từ mẫu:
   ```bash
   cd server
   cp .env.example .env
   ```
2. Điền `EXTERNAL_IP`, `INTERNAL_IP`, `COTURN_AUTH_SECRET` và `COTURN_STATELESS_NONCE_SECRET` (tạo bằng `openssl rand -hex 32`).
3. Khởi chạy Signaling + Coturn:
   ```bash
   docker compose up -d
   ```
4. Tạo chứng chỉ TLS cho IP hoặc domain (nếu tự ký):
   ```bash
   ./docker/generate_certs.sh api.yourdomain.com /var/lib/crossdesk/certs
   ```

## Bản quyền & Nguồn gốc (GPL-3.0)

**Ultra Remote** được phát triển dựa trên mã nguồn mở [CrossDesk](https://github.com/kunkundi/crossdesk) (kèm `crossdesk-server` và `crossdesk-web-client`) và được phân phối theo giấy phép **GNU General Public License v3.0 (`GPL-3.0-only`)** — xem chi tiết tại [LICENSE](LICENSE).

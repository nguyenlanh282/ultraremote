# Ultra Remote — Bản Tiếng Việt & Bảng Tính Năng

<div align="center">
  <img src="docs/images/ultra-remote-banner.svg" width="440" alt="Ultra Remote" />
  <p><strong>Phần mềm điều khiển máy tính từ xa đa nền tảng, độ trễ thấp, tự chủ máy chủ tại <code>https://ultraremote.app/</code></strong></p>
</div>

## Bảng tổng hợp tính năng Ultra Remote

| Nhóm tính năng | Tính năng chi tiết | Nền tảng hỗ trợ |
| --- | --- | --- |
| **Kết nối & Truyền hình ảnh** | P2P WebRTC trực tiếp (tự động chuyển tiếp TURN khi qua NAT nghiêm ngặt), mã hóa đầu-cuối DTLS-SRTP | Tất cả nền tảng |
| **Bộ giải mã phần cứng** | H.264 / H.265 / AV1 (tối ưu phần cứng Intel Quick Sync, NVENC, Apple VideoToolbox, AMF), hỗ trợ 30/60/120/144 FPS | Windows, macOS, Linux, Mobile, Web |
| **DeskHub (Tường đa màn hình)** | Theo dõi & điều khiển đồng thời nhiều máy tính từ xa trên một giao diện hợp nhất | Desktop (Win/Mac/Linux) |
| **Truyền tệp & Bảng nhớ tạm** | Kéo thả/duyệt cây thư mục, truyền tệp hai chiều tốc độ cao, đồng bộ văn bản & tệp qua Clipboard | Desktop, Mobile, Web |
| **Điều khiển & Âm thanh** | Chuyển đổi đa màn hình, chỉnh độ phân giải từ xa, chuột tương đối/chuột ảo, bàn phím ảo, micro ảo hai chiều (macOS Virtual Mic) | Desktop, Mobile, Web |
| **Bảo mật & Quyền riêng tư** | Màn hình riêng tư (Privacy Screen / Black Screen), tự khóa máy khi ngắt kết nối, chỉ cho phép thiết bị tin cậy, xác thực mật khẩu 6 ký tự | Desktop, Mobile |
| **Kết nối mạng nội bộ (LAN)** | Kết nối trực tiếp qua địa chỉ IP nội bộ không cần đi qua máy chủ trung gian | Desktop, Mobile |
| **Web Client (Trình duyệt)** | Điều khiển trực tiếp không cần cài đặt app tại `https://ultraremote.app/`, hỗ trợ PC & điện thoại | Chrome, Safari, Edge, Firefox |
| **Terminal CLI & AI Agent MCP** | Điều khiển từ dòng lệnh (`@ultraremote/cli`) và kết nối AI Agent qua chuẩn MCP (`@ultraremote/mcp`) | macOS, Linux, Windows |
| **Tự chủ hạ tầng (Self-Host)** | Đóng gói sẵn Docker Compose (Signaling Server + Coturn TURN + chứng chỉ TLS tự động cho IP/Domain) trong `server/` | Linux VPS / Docker |
| **Đa ngôn ngữ** | Hỗ trợ đầy đủ **13 ngôn ngữ**, tích hợp sẵn **Tiếng Việt (`vi`)** với 1.099 chuỗi bản địa hóa cho toàn bộ nền tảng | Desktop, Android, iOS, HarmonyOS, Web |

## Cấu hình máy chủ mặc định & DNS Cloudflare (`ultraremote.app`)

- **Trang chủ:** `https://ultraremote.app/` (Cloudflare Pages / Proxy 🟠)
- **Web Client:** `https://web.ultraremote.app/` (Cloudflare Pages / Proxy 🟠)
- **Signaling Server (WSS):** `api.ultraremote.app:9099` (**DNS Only ⚪ — Tắt Proxy**)
- **STUN / TURN (Coturn):** `api.ultraremote.app:3478` (**DNS Only ⚪ — Tắt Proxy**)
- **Cập nhật phiên bản:** `https://ultraremote.app/version.json` & `https://ultraremote.app/downloads/`

| Loại | Tên (Name) | Giá trị (Target) | Trạng thái Cloudflare |
| --- | --- | --- | --- |
| `CNAME` / `A` | `@` (`ultraremote.app`) | Cloudflare Pages / IP Web | **Proxied 🟠** (HTTPS tự động) |
| `CNAME` / `A` | `web` (`web.ultraremote.app`) | Cloudflare Pages / IP Web | **Proxied 🟠** (HTTPS tự động) |
| `A` | `api` (`api.ultraremote.app`) | IP VPS chạy Docker `server/` | **DNS Only ⚪ (Bắt buộc tắt Proxy)** |

> **Lưu ý Cloudflare:** Bản ghi `api.ultraremote.app` bắt buộc để **DNS Only (mây xám ⚪)** vì Cloudflare Proxy không chuyển tiếp cổng TCP `9099` (Signaling WSS) và UDP `3478` / `50000–60000` (Coturn TURN).

## Cài đặt nhanh máy chủ tự host (`server/`)

```bash
cd server
cp .env.example .env
# Điền EXTERNAL_IP, INTERNAL_IP, COTURN_AUTH_SECRET, COTURN_STATELESS_NONCE_SECRET
docker compose up -d
./docker/generate_certs.sh api.ultraremote.app /var/lib/crossdesk/certs
```

## Bản quyền

Ultra Remote phát triển dựa trên mã nguồn mở CrossDesk và tuân thủ giấy phép **GNU GPL v3.0 (`GPL-3.0-only`)** — xem [LICENSE](LICENSE).

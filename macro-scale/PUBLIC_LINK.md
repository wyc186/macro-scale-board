# 看板访问入口（2026-12-17 建立）

## 主入口：Tailscale（快、稳，需要设备装 Tailscale）

    http://desktop-iq0p5ji.tail656f4f.ts.net:8080/kb.html

- 你的 Tailscale 账号（wycpp123@）下的设备都能打开；手机装 Tailscale 并登同一账号即可。
- 由 `tailscale serve --bg --http=8080 8765` 提供；本机服务 `python -m http.server 8765 --directory outputs`。
- 每次 refresh_board 后自动是最新版（服务直接读 outputs/kb.html）。

## 公网入口（localhost.run，免费，会被限速，链接可能变）

    https://40f58e0498126a.app.lhr.life/kb.html

- 免费隧道会限速（1MB 页面可能很慢）；进程重启后 URL 会变，新 URL 写在 `PUBLIC_LINK.txt`。
- 想"永久稳定 + 真正公开"：给用户以下任一
  - Tailscale 管理后台开启 HTTPS Certificates → `tailscale funnel 8080 on`（得到 https://desktop-iq0p5ji.tail656f4f.ts.net 公网地址）；
  - 或提供 GitHub Pages / Cloudflare Pages / Netlify 的账号 token，我改成 CI 上传。
- 已注册 Windows 计划任务 `DSH_Dash_Publish`（每 5 分钟检查并保活本地 server + SSH 隧道，写 PUBLIC_LINK.txt）。

## 保活脚本

`publish_dash.ps1`（同一目录）：确保 http.server 与 SSH 隧道在跑；隧道 URL 写入 PUBLIC_LINK.txt。

# 公开托管（静态）方案

现状：本机没有 GitHub / Cloudflare / Netlify 登录凭证，需要用户提供一个 token。

## A. GitHub Pages（推荐）
1. 新建一个 **public** 空仓库，例如 macro-scale-board
2. 生成 token（Settings → Developer settings → Personal access tokens）
   - 经典 token：勾 repo（含 Pages 权限）
   - 或 fine-grained：只选该仓库，Contents = Read and write、Pages = Read and write、Metadata = Read
3. 把 token 发给我（只保存在本机）
4. 我运行 publish_ghpages.ps1（在 research/macro-scale/）→ 推 kb.html → 开 Pages
   地址：https://<owner>.github.io/<repo>/kb.html

## B. Cloudflare Pages
1. 给我 CLOUDFLARE_API_TOKEN（Account → Cloudflare Pages: Edit）+ Account ID
2. 我用 wrangler pages deploy 上传 outputs/

## 访问控制
- 选 public：任何拿到链接的人都能看，无登录

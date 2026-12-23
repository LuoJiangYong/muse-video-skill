---
id: "official"
name: "官方直连（Official Direct）"
category: "official"
sponsored: false
verification_status: "verified"
qa_date: "2026-12-09"
console_visible: true
protocols:
  - "rest_async"
  - "ark_compat"
auth:
  env_api_key: "ARK_API_KEY / DASHSCOPE_API_KEY / KLING_API_KEY / SAND_API_KEY"
  env_base_url: ""
  default_base_url: ""
  mcp_endpoint: ""
asset_upload_mode: "multipart"
supported_models:
  doubao-seedance-2-0-260128: "doubao-seedance-2-0-260128"
  doubao-seedance-2.5: "doubao-seedance-2.5"
  magi-2: "magi-2"
  kling-v3-omni: "kling-v3-omni"
  wan2.7-i2v: "wan2.7-i2v"
  wan2.7-r2v: "wan2.7-r2v"
  MiniMax-Hailuo-2.3: "MiniMax-Hailuo-2.3"
  google-flow-omni1.2-flash: "google-flow-omni1.2-flash"
allowed_hosts:
  - "ark.cn-beijing.volces.com"
  - "dashscope.aliyuncs.com"
  - "api.sand.ai"
  - "api.klingai.com"
  - "api.minimax.chat"
  - "generativelanguage.googleapis.com"
docs_url: "references/compilers/INDEX.md"
pricing_url: ""
community_perk: "一等默认通道 · 零中间跳 · 原生全参数支持"
summary: "各模型厂商官方原生 API / CLI / Web 工作台直连（默认一等通道，零代理开销）"
---

# 执行通道：官方直连（Official Direct）

> **定位**：Muse Video 的**默认一等公民通道**。所有编译产出默认以各模型厂商官方原生接口、CLI 或官方 Web 工作台为权威目标，保持技术中立、零供应商锁定。

---

## 厂商官方路由对照

| 模型族 | 官方适配器规范 | 鉴权环境变量 / 工具 |
|---|---|---|
| Seedance 2.0 / 2.5 | `references/compilers/seedance.md` | `arkcli` / `ARK_API_KEY` |
| Sand.ai MAGI-2 | `references/compilers/sand-magi2.md` | `SAND_API_KEY` |
| 可灵 Kling | `references/compilers/kling.md` | `KLING_API_KEY` 或可灵 Web |
| 阿里通义万相 Wan | `references/compilers/alibaba-wan.md` | `DASHSCOPE_API_KEY` + OSS |
| MiniMax 海螺 | `references/compilers/minimax-hailuo.md` | `MINIMAX_API_KEY` 或海螺 Web |
| Google Flow / Veo 3.1 | `references/compilers/google-flow-veo.md` | Flow Web 或 `GEMINI_API_KEY` |

## 适用场景

- 商业精出、企业数据合规、已有对应云厂商账单或需要第一时间使用官方最新私有参数（如 Seedance 2.5 `draft_mode`、Kling `camera_control`、Flow SceneBuilder）。

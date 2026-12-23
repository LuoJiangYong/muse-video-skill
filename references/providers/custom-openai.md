---
id: "custom-openai"
name: "自定义兼容 Endpoint（Custom Gateway）"
category: "custom"
sponsored: false
verification_status: "verified"
qa_date: "2026-12-23"
console_visible: true
protocols:
  - "openai_compat"
  - "rest_async"
auth:
  env_api_key: "MUSE_API_KEY"
  env_base_url: "MUSE_BASE_URL"
  default_base_url: "https://your-gateway.example.com/v1"
  mcp_endpoint: ""
asset_upload_mode: "public_url"
supported_models:
  doubao-seedance-2-0-260128: "doubao-seedance-2-0-260128"
  magi-2: "magi-2"
  kling-v3-omni: "kling-v3-omni"
  wan2.7-i2v: "wan2.7-i2v"
  MiniMax-Hailuo-2.3: "MiniMax-Hailuo-2.3"
allowed_hosts: []
docs_url: "docs/ADAPTER_SPEC.md"
pricing_url: ""
community_perk: "开源内置 · 适配任意自建代理、私有部署或兼容网关"
summary: "面向任意自建中转、私有部署或兼容 OpenAI / 异步视频协议的自定义网关"
---

# 执行通道：自定义兼容 Endpoint（`custom-openai`）

> **定位**：开源内置的标准参考适配器，供用户连接任意自建代理、企业内部网关或未内置的兼容 REST 平台；同时作为第三方平台提交 PR 的代码范本（对应实现见 `adapters/providers/custom_openai.py`）。

---

## 1. 环境变量配置

```bash
export MUSE_BASE_URL="https://your-gateway.example.com/v1"
export MUSE_API_KEY="your-api-key"
# 可选：覆盖编译产物中的默认模型名
export MUSE_MODEL_OVERRIDE="kling-v3-omni"
```

---

## 2. 使用方式（先干跑、再单镜试跑）

```bash
# 1. 干跑校验（0 费用、0 网络请求）
python adapters/runner.py --input <project-state.json> --provider custom-openai --dry-run

# 2. 显式单镜试跑（产物落盘至 renders/sN/shot_pM.mp4，自动记录 render-manifest.json）
python adapters/runner.py --input <project-state.json> --provider custom-openai --shots S01 --execute

# 3. 断点续传（已有 task_id 的镜头仅继续轮询，绝不重复提交扣费）
python adapters/runner.py --input <project-state.json> --provider custom-openai --resume --execute
```

---

## 3. 兼容协议约定

- **任务提交**：`POST <MUSE_BASE_URL>/videos/generations`（可通过 `MUSE_SUBMIT_PATH` 覆写）
- **状态查询**：`GET <MUSE_BASE_URL>/videos/generations/{task_id}`（可通过 `MUSE_POLL_PATH` 覆写）
- **鉴权头**：`Authorization: Bearer <MUSE_API_KEY>`
- **参考图传递**：优先读取 `file_registry[].remote_refs.public_url`；如仅存在本地图且网关支持 Base64 Data URI，可传 `--inline-base64`。

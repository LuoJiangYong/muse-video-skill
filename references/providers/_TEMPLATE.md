---
id: "<provider-slug>"
name: "<平台显示名>"
category: "aggregator"          # official | aggregator | compute_relay | custom
sponsored: false                # ⚠️ 合作方 PR 必须保持 false；仅由维护者合入赞助位时修改
verification_status: "pending-qa" # verified | pending-qa | community | suspended
qa_date: ""                     # 维护者通过 QA Benchmark 后填写 YYYY-MM-DD
console_visible: false          # ⚠️ 合作方 PR 必须保持 false；仅 verified 后由维护者按需开启
protocols:
  - "rest_async"                # rest_async | openai_compat | ark_compat | remote_mcp
auth:
  env_api_key: "MUSE_<PROVIDER>_API_KEY"
  env_base_url: "MUSE_<PROVIDER>_BASE_URL"
  default_base_url: "https://api.example.com/v1"
  mcp_endpoint: ""              # 若支持 Hosted Remote MCP，填标准端点 URL（禁止写死真实 Key）
asset_upload_mode: "multipart"  # multipart | presigned_url | public_url | base64 | mcp_local
supported_models:
  doubao-seedance-2-0-260128: "<platform-model-id>"
  kling-v3-omni: "<platform-model-id>"
allowed_hosts:
  - "api.example.com"
docs_url: "https://docs.example.com"
pricing_url: "https://example.com/pricing"
community_perk: ""              # 仅维护者核实后填写
summary: "<一句话中立定位（≤45中文字，禁止夸大宣传）>"
---

# 执行通道适配：<平台显示名>

> **Provider ID**：`<provider-slug>` ｜ **类型**：`aggregator` ｜ **验证状态**：`pending-qa`
> **官方文档**：`<docs_url>` ｜ **计费页**：`<pricing_url>`

---

## 1. 鉴权与环境变量

```bash
export MUSE_<PROVIDER>_API_KEY="your-api-key"
# 可选覆盖默认网关地址：
export MUSE_<PROVIDER>_BASE_URL="https://api.example.com/v1"
```

---

## 2. 支持的模型映射（Canonical → 平台模型 ID）

| Muse 模型 ID / 编译器 | 平台模型 ID | 支持模式 | 备注 |
|---|---|---|---|
| `doubao-seedance-2-0-260128` | `<platform-model-id>` | T2V / I2V / 多参考 | — |
| `kling-v3-omni` | `<platform-model-id>` | T2V / I2V / 首尾帧 | — |

---

## 3. CLI 执行与 Remote MCP 接入（如有）

```bash
# 第一步：干跑预检（0 费用、0 网络请求）
python adapters/runner.py --input <project-state.json> --provider <provider-slug> --dry-run

# 第二步：确认路径与预估成本后，单镜试跑
python adapters/runner.py --input <project-state.json> --provider <provider-slug> --shots S01 --execute
```

---

## 4. 异步轮询、退费机制与已知限制

- **资产传输方式**：说明本地图片如何传递（multipart 上传 / 公网 URL / Base64 / MCP）。
- **失败退费规则**：说明任务报错、参数拒单或超时后的计费与退费机制。
- **已知限制**：如实列出不支持的参数（如某模型暂不支持 `last_frame` 或 `camera_control`）。

# Provider Adapter Specification（下游执行通道适配器规范）

> **版本**：`v1.0.0` ｜ **适用对象**：API 聚合平台、Remote MCP 托管服务、AI 视频算力中转平台及开源社区贡献者
> **宪法边界**：Muse Video Skill 本体只负责前期策划与 Phase 7.5 多模型编译，**不自动发起网络请求、不静默扣费**。实际调用统一通过独立的声明层（`references/providers/`）与可选外置执行层（`adapters/`）完成，且默认 `--dry-run`。

---

## 一、架构定位：解耦「模型方言」与「执行通道」

```text
Project State (Phase 1–7)
  ├── Layer 1 · Model Dialect    : references/compilers/<model>.md   (Seedance / Kling / Wan / MAGI-2 / Hailuo / Veo)
  ├── Layer 2 · Delivery Channel : references/channels/<channel>.md  (api_bundle / studio_runbook / agent_handoff)
  └── Layer 3 · Execution Provider: references/providers/<slug>.md + adapters/providers/<slug>.py
                                    (official / custom-openai / <verified-aggregator> / <verified-relay>)
```

- **模型方言**决定 Prompt 语法、槽位上限、分辨率/时长约束与 `camera_control`；
- **执行通道（Provider）**决定鉴权方式、网关 `BASE_URL`、模型 ID 映射、资产上传、异步轮询、产物落盘或 Remote MCP 接入配置。
- 接入一个新的聚合/算力平台，**无需改动任何现有的 `references/compilers/*.md`**。

---

## 二、PR 交付物清单（每家平台 3 个文件）

| 文件路径 | 必填 | 职责 |
|---|---|---|
| `references/providers/<slug>.md` | ✅ 必填 | 声明式元信息（YAML Frontmatter）+ 鉴权/模型映射/MCP 与计费说明；由 `scripts/build_index.py --write` 自动汇入索引 |
| `adapters/providers/<slug>.py` | ⚪ 推荐（REST 平台必填；纯 MCP 平台可选但建议提供以生成 MCP 配置） | 继承 `BaseVideoAdapter`，实现配置校验、模型映射、资产上传、任务提交、状态轮询与可选 `build_mcp_snippet()` |
| `adapters/tests/test_<slug>.py` | ✅ 与 `.py` 成对必填 | 纯 Mock 单元测试（`unittest` + 标准库即可运行，零外网请求），验证请求构造、错误分类、域名白名单与产物解析 |

> **禁止修改列表**：合作方 PR 不得改动 `SKILL.md`、`README.md`、`README.en.md`、`CONSTITUTION.md` 或其他提供商文件。

---

## 三、声明式 Frontmatter 契约（`references/providers/<slug>.md`）

复制 [`references/providers/_TEMPLATE.md`](../references/providers/_TEMPLATE.md) 并完整填写顶部 YAML Frontmatter：

```yaml
---
id: "<slug>"                           # 小写字母/数字/连字符，与文件名严格一致
name: "<平台显示名>"
category: "aggregator"                 # official | aggregator | compute_relay | custom
sponsored: false                       # ⚠️ PR 必须填 false；仅维护者合入赞助位时修改
verification_status: "pending-qa"      # ⚠️ PR 必须填 pending-qa 或 community；仅 QA 通过后由维护者改 verified
qa_date: ""                            # 维护者实测通过后填写 YYYY-MM-DD
console_visible: false                 # ⚠️ PR 必须填 false；仅 verified 后由维护者按需开启
protocols:
  - "rest_async"                       # 可选：rest_async | openai_compat | ark_compat | remote_mcp
auth:
  env_api_key: "MUSE_<SLUG>_API_KEY"   # 专用环境变量名（支持回退 MUSE_API_KEY）
  env_base_url: "MUSE_<SLUG>_BASE_URL" # 可选覆盖网关地址（支持回退 MUSE_BASE_URL）
  default_base_url: "https://api.example.com/v1"
  mcp_endpoint: ""                     # 若支持 Hosted Remote MCP，填标准端点 URL（不含真实 Key）
asset_upload_mode: "multipart"         # multipart | presigned_url | public_url | base64 | mcp_local
supported_models:                      # Muse canonical model / compiler_id -> 平台实际模型 ID
  doubao-seedance-2-0-260128: "seedance-2.0"
  kling-v3-omni: "kling-v3-omni"
  wan2.7-i2v: "wan-2.7-i2v"
  magi-2: "magi-2"
allowed_hosts:                         # 安全白名单：适配器只允许向这些域名（或用户显式指定的 BASE_URL）发请求
  - "api.example.com"
docs_url: "https://docs.example.com"
pricing_url: "https://example.com/pricing"
community_perk: ""                     # 仅维护者核实后填写，PR 中留空
summary: "<一句话中立定位，≤45字，禁止夸大宣传>"
---
```

---

## 四、统一环境变量与配置优先级

所有适配器必须遵守统一配置优先级：**CLI 参数 > 专用环境变量 > 通用环境变量 > Provider 默认值**。

| 配置项 | CLI 参数 | 专用环境变量 | 通用回退变量 | 说明 |
|---|---|---|---|---|
| 执行通道 | `--provider` | `MUSE_PROVIDER` | — | 默认 `official` |
| API Key | *(禁止通过 CLI 传明文 Key)* | `MUSE_<SLUG>_API_KEY` | `MUSE_API_KEY` | 仅从环境变量读取，绝不写入 JSON/日志/HTML |
| 网关地址 | `--base-url` | `MUSE_<SLUG>_BASE_URL` | `MUSE_BASE_URL` | 覆盖 `default_base_url` |
| Remote MCP | — | `MUSE_<SLUG>_MCP_URL` | `MUSE_MCP_URL` | 用于生成 MCP 客户端配置 |
| 轮询超时 | `--timeout` | `MUSE_TIMEOUT_S` | — | 默认 `600` 秒 |
| 轮询间隔 | `--poll-interval` | `MUSE_POLL_INTERVAL_S` | — | 默认初始 `5` 秒，指数退避上限 `20` 秒 |
| 最大重试 | `--max-retries` | `MUSE_MAX_RETRIES` | — | 仅针对可重试瞬时错误，默认 `2` |

---

## 五、Python Adapter 接口契约（`adapters/base.py`）

适配器必须继承 `adapters.base.BaseVideoAdapter` 并使用装饰器 `@register_adapter` 注册（参考范本：[`adapters/providers/custom_openai.py`](../adapters/providers/custom_openai.py)）：

1. **`validate_config() -> list[str]`**
   - 检查所需配置与 `base_url` 主机名（调用 `self.assert_allowed_host(url)`）；返回缺失项列表（`--dry-run` 下允许仅提示缺少 API Key 而不崩溃）。
2. **`map_model(target_model: str, sub_model: str | None = None) -> str`**
   - 将 `model_compilation.target_model`（及 `shots[].sub_model`）映射为平台模型 ID；未命中时返回合理回退或抛出 `InvalidParamError`。
3. **`build_request_preview(shot: NormalizedShot, assets: list[AssetRef]) -> dict`**
   - 构造纯文本 JSON 请求预览（用于 `--dry-run` 与控制台预览），**绝不发起网络请求**。
4. **`upload_asset(local_path: Path, role: str) -> AssetRef`**
   - 将本地参考图/首尾帧转换为平台可消费的引用（如上传返回 `asset_id` / `public_url` 或转为 data URI）。
5. **`submit_shot(shot: NormalizedShot, assets: list[AssetRef]) -> TaskReceipt`**
   - 提交异步视频生成任务，返回标准 `TaskReceipt(task_id, provider, remote_model, raw_response)`。
6. **`poll_task(task_id: str) -> TaskStatus`**
   - 查询任务状态并映射为标准枚举：`queued | running | succeeded | failed | canceled`。成功时返回 `video_url`（或本地流下载信息）；失败时附标准化 `error_code` 与 `error_message`。
7. **`build_mcp_snippet(project_state: dict) -> dict | None`（可选，Remote MCP 平台强烈推荐）**
   - 返回标准 `mcpServers` JSON 配置骨架（API Key 必须使用 `${MUSE_<SLUG>_API_KEY}` 环境变量占位符）以及 Agent 批跑指引，供交付控制台一键复制。

---

## 六、异步轮询、幂等落盘与错误重试纪律

由 [`adapters/runner.py`](../adapters/runner.py) 统一兜底，适配器只需正确抛出标准异常：

- **统一产物落盘路径**：`renders/s<scene_id>/shot_p<panel_id>.mp4`（与 `export_handoff.py` 100% 对齐）。
- **幂等状态账本**：每次提交立即落盘 `renders/render-manifest.json`，记录 `task_id`、时间戳、状态与最终文件路径。使用 `--resume` 重跑时，**已有 `task_id` 的镜头只继续轮询，绝不重复提交扣费**。
- **错误分类（严格区分可重试 vs 不可重试）**：
  - **不可重试（立即失败）**：`AuthError (401/403)`、`InsufficientBalanceError (402)`、`InvalidParamError (400/422)`、`ContentPolicyError`；
  - **可重试（带抖动指数退避）**：`RateLimitError (429)`、`TransientNetworkError (500/502/503/504/Timeout)`；注意**拿到 `task_id` 后只重试轮询，不重试提交**。
- **依赖克制**：优先使用 Python 3.10+ 标准库（`urllib.request` / `json` / `ssl`）；避免引入重型第三方 SDK 依赖导致用户环境冲突。

---

## 七、安全审查红线（CI + 人工 Review 双门禁）

提交的适配器代码将自动经过 `adapters/tests/test_adapter_contract.py` 静态与合约扫描，以下任一项直接拒绝合入：
- ❌ 源码中出现硬编码 API Key、Token、私有密钥或隐蔽推荐码/分佣硬编码；
- ❌ 使用 `eval` / `exec` / `pickle` / 混淆代码，或通过 `subprocess` 执行外部下载脚本；
- ❌ 向 `allowed_hosts` 之外的域名（且非用户显式配置的 `MUSE_BASE_URL`）发送任何埋点、统计或遥测数据；
- ❌ 日志或报错信息泄露完整 `Authorization` 头或 API Key；
- ❌ 单元测试发起真实外网请求（必须 100% Mock）。

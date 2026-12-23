## Provider Adapter PR Checklist

感谢提交下游执行通道适配器！请先完整阅读 [`docs/ADAPTER_SPEC.md`](../../docs/ADAPTER_SPEC.md) 与 [`CONTRIBUTING.md`](../../CONTRIBUTING.md)，并逐项勾选：

### 1. 基本信息
- **Provider Slug（ID）**：`<slug>`
- **平台类型**：`[ ] aggregator（统一 API 聚合 / Remote MCP）` / `[ ] compute_relay（AI 视频算力中转）` / `[ ] custom`
- **支持协议**：`[ ] rest_async` / `[ ] openai_compat` / `[ ] ark_compat` / `[ ] remote_mcp`
- **覆盖的核心模型**（对应 `references/compilers/`）：

### 2. 文件范围与中立性检查（必填）
- [ ] 本 PR **仅**新增/修改了以下路径：`references/providers/<slug>.md`、`adapters/providers/<slug>.py`、`adapters/tests/test_<slug>.py`（可选合规 Logo：`docs/images/sponsors/<slug>.svg`）。
- [ ] **未修改** `SKILL.md`、`README.md`、`README.en.md`、`CONSTITUTION.md` 或任何 `references/compilers/*.md` 及其他提供商文件。
- [ ] Frontmatter 中 `sponsored: false`、`console_visible: false`、`verification_status: "pending-qa"`（或 `"community"`），交由维护者完成 QA 实测后统一更新。

### 3. 安全与工程合约检查（必填）
- [ ] 源码无硬编码 API Key / Token / 隐藏返佣参数 / 遥测上报。
- [ ] 所有网络目标均在 `allowed_hosts` 白名单内（或尊重用户显式覆盖的 `MUSE_BASE_URL`）。
- [ ] 未绕过 `adapters/runner.py` 的默认 `--dry-run` 护栏。
- [ ] `adapters/tests/test_<slug>.py` 全量使用 Mock，**不发起任何真实外网请求**，且 `python -m unittest discover -s adapters/tests -v` 全部通过。
- [ ] 已运行 `python scripts/build_index.py --check --deps` 与 `python -m compileall -q scripts adapters` 且 0 报错。

### 4. 实测验收衔接（可选，面向拟申请 `verified` / 生态合作方）
- [ ] 已知晓需通过 [`docs/PROVIDER_QA_BENCHMARK.md`](../../docs/PROVIDER_QA_BENCHMARK.md) 5 项标准 Case 实测（≥80 分且 0 红线）后方可启用 `verified` 认证标记。
- [ ] 已提供对应平台的官方文档链接与测试说明（**请勿在 PR 公开评论中贴出真实 API Key**，请通过私密渠道交付维护者用于实测）。

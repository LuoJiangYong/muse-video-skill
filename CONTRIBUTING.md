# Contributing to Muse Video Skill

感谢你为 **Muse Video Skill** 贡献内容与生态适配！本项目遵循 [`CONSTITUTION.md`](CONSTITUTION.md) 的五条设计宪法（高内聚、低耦合、可扩展、易维护、高效简洁），并坚持 **技术中立、非独家、透明可验证** 的开源准则。

---

## 贡献类型总览

| 贡献类型 | 修改/新增路径 | 参考模板与规范 | 必过校验 |
|---|---|---|---|
| **1. 影视/广告标杆案例** | `references/cases/<ID>.md` | [`references/cases/_TEMPLATE.md`](references/cases/_TEMPLATE.md) | `python scripts/build_index.py --check --deps` |
| **2. 视频模型方言编译器** | `references/compilers/<id>.md` | [`references/compilers/_TEMPLATE.md`](references/compilers/_TEMPLATE.md) | `python scripts/build_index.py --check --deps` |
| **3. 下游执行通道 / API 聚合平台适配器** | `references/providers/<slug>.md`<br>`adapters/providers/<slug>.py`<br>`adapters/tests/test_<slug>.py` | [`docs/ADAPTER_SPEC.md`](docs/ADAPTER_SPEC.md)<br>[`docs/PROVIDER_QA_BENCHMARK.md`](docs/PROVIDER_QA_BENCHMARK.md) | `python scripts/build_index.py --check --deps`<br>`python -m unittest discover -s adapters/tests` |
| **4. 场景模板 / 脚本缺陷修复** | `references/scenes/` 或 `scripts/` | [`CONSTITUTION.md`](CONSTITUTION.md) | `.github/workflows/quality-gate.yml` 全量通过 |

---

## 面向 API 聚合平台 / 算力中转合作方的 PR 须知

如果你代表第三方视频 API 聚合平台、Remote MCP 服务或 AI 视频算力中转平台提交执行适配器 PR，请务必阅读 [`docs/ADAPTER_SPEC.md`](docs/ADAPTER_SPEC.md) 并遵守以下红线：

1. **官方直连始终为一等公民**：适配器作为可选的 `--provider <slug>` 通道接入，**不得修改任何官方直连逻辑或既有 `references/compilers/*.md` 模型方言文件**。
2. **文件改动范围白名单**：合作方 PR 仅允许新增或修改以下路径：
   - `references/providers/<slug>.md`（`sponsored` 与 `console_visible` 必须保持 `false`，`verification_status` 必须为 `pending-qa` 或 `community`）
   - `adapters/providers/<slug>.py`（可选：纯 HTTP REST / OpenAI 兼容 / MCP 配置导出）
   - `adapters/tests/test_<slug>.py`（纯 Mock 单元测试，严禁发真实网络请求）
   - **禁止**在合作方 PR 中修改 `SKILL.md`、`README.md`、`README.en.md`、`CONSTITUTION.md` 或其他提供商的文件。
3. **先实测、后上架**：赞助位、README 推荐展示、`verified` 认证标记与交付控制台默认可见通道（`console_visible: true`），**仅在项目维护者依据 [`docs/PROVIDER_QA_BENCHMARK.md`](docs/PROVIDER_QA_BENCHMARK.md) 完成实测打分（≥ 80 分且 0 红线）后，由维护者单独提交开启**。
4. **安全与透明**：
   - 严禁硬编码 API Key、隐藏邀请码/返佣参数或非业务必需的遥测回传；
   - 严禁向 `allowed_hosts` 白名单外的域名发起请求；
   - `adapters/runner.py` 默认为 `--dry-run`，任何适配器不得绕过干跑确认机制。

---

## 本地提交前自检

```bash
# 1. 全脚本与适配器语法检查
python -m compileall -q scripts adapters

# 2. 案例 / 编译器 / Provider 索引与死链检查
python scripts/build_index.py --check --deps

# 3. 适配器合约与安全静态测试（零外网请求）
python -m unittest discover -s adapters/tests -v

# 4. Schema 契约检查
python scripts/validate_state.py --input assets/examples/studio-ad-full/project-state.json --phase 7
```

> **提示**：`references/cases/INDEX.md`、`references/compilers/INDEX.md` 与 `references/providers/INDEX.md` 均由 `scripts/build_index.py --write` 自动生成，**禁止手动编辑**。

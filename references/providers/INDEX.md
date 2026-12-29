# 下游执行通道索引 — Execution Providers Index

> 本文件由 `scripts/build_index.py --write` 从 `references/providers/<id>.md` 的 YAML Frontmatter 自动生成。
> **禁止手动编辑**——新增执行通道适配器请先阅读 [`docs/ADAPTER_SPEC.md`](../../docs/ADAPTER_SPEC.md) 与 [`docs/PROVIDER_QA_BENCHMARK.md`](../../docs/PROVIDER_QA_BENCHMARK.md)。
> **中立原则**：`official`（官方直连）始终为默认一等通道；第三方聚合/算力通道仅在通过 QA 实测验收后授予 `verified`。

---

## 已注册执行通道矩阵

| ID | 通道名称 | 类型 | 状态 | 赞助标注 | 协议 | 资产传输 | 说明 | 规范文件 |
|------|------|------|------|------|------|------|------|------|
| `official` | 官方直连（Official Direct） | 官方直连（默认） | ✅ 已实测 | — | `rest_async`, `ark_compat` | `multipart` | 各模型厂商官方原生 API / CLI / Web 工作台直连（默认一等通道，零代理开销） | `references/providers/official.md` |
| `custom-openai` | 自定义兼容 Endpoint（Custom Gateway） | 开源自定义 | ✅ 已实测 | — | `openai_compat`, `rest_async` | `public_url` | 面向任意自建中转、私有部署或兼容 OpenAI / 异步视频协议的自定义网关 | `references/providers/custom-openai.md` |
| `hiapi` | HiAPI | 统一 API / MCP 聚合 | ✅ 已实测 | `Sponsored` | `rest_async` | `multipart` | 一个 Key 调用 150+ 图像/视频/音频/文本模型，按量付费，失败自动退费 | `references/providers/hiapi.md` |

---

## 可选执行器干跑命令（默认不产生费用）

```bash
python adapters/runner.py --input <project-state.json> --provider <provider-id> --dry-run
```

---

*自动生成于 2026-12-29 | build_index.py v0.7.0 | 执行通道总数：3*

---
id: "ANTI-XXX"
title: "<失败模式简明标题>"
severity: critical              # critical | high | medium
category: physics_topology      # physics_topology | ref_contamination | style_drift | video_workflow | continuity_blocking | copy_slop
trigger_phases: ["6", "7.5"]
trigger_models: ["all"]         # 如 ["google-flow-veo", "seedance", "seedream-5.5"] 或 ["all"]
related_capsules: ["CAP-001"]
linter_rule: "DYN-002"          # 若暂无对应规则填 "—"
evidence_project: "<实测项目名或通用实测>"
date: "2026-12-29"
---

# ANTI-XXX — <失败模式简明标题>

> **一句话教训**：……

## 一、翻车现象与制作代价（Symptom）

- ……

## 二、原始错误解剖（Before — Broken Prompt / Frame）

```text
[原错误首帧描述 / 错误 Prompt / 错误配置]
```

- **致命缺陷点**：……

## 三、底层根因诊断（Root Cause）

- ……

## 四、修正后对照（After — Verified Fix）

```text
[修正后的首帧构图 / 安全 Prompt / 工作流策略]
```

- **为何一次过**：……

## 五、剧组自动防线（Guardrails）

- **经验胶囊**：`references/capsules/<CAP-file>.md`
- **零 LLM Linter**：`scripts/lint_creative.py`（规则 `...`）
- **责任角色**：`continuity-supervisor` / `dp` / `review-council`

---
id: CAP-005
title: "Google Flow 首帧图生视频与参考图/角色卡互斥及 720p→1080p 重塑流"
severity: high
status: verified
trigger_phases: [1, 6, 7.5]
trigger_models: [google-flow-veo]
trigger_scenes: [studio-ad, product-demo, sci-fi, custom]
tags:
  - Google Flow
  - 首帧互斥
  - 角色卡
  - 1080p重塑
  - Web沙盒
  - 计费
evidence_project: peach-oolong-wonderland
date: "2026-12-09"
---

# CAP-005 — Google Flow Web 端实测三条硬规则

## 典型症状（Symptom）
- 按纸面设想在 Flow 里同时传“首帧图 + 2 张参考图 + 角色卡”，触发助手反问或报错；或试图让浏览器 PWA 直接读取 `D:\...` 本地绝对路径失败；或找不到 1080p 直出选项。

## 深层根因（Root Cause）
- Google Flow 实际运行时存在三条与早期 API 文档不同的产品约束：纯 Web 沙盒无本地盘读写权限、默认主力模型 `Omni 1.2 Flash` 原生出片为 720p/360p（下载时提供 1080p 高清重塑）、且「首帧图生视频」模式不支持同时附加参考图或角色卡。

## 可执行硬规则（Fix Rule）
1. **Step 0 一次性批量拖库**：开跑前把 `frames/` 内全部素材一次性全选拖入 Flow 画布/资产库，后续直接按文件名引用，杜绝逐镜重复上传。
2. **双轨路由不混用**：
   - **中远景/大场面（已在 Seedream 首帧烘焙完毕）** → 优先用 **纯单张首帧图生视频**，100% 锁定构图；
   - **近景人脸/高保真产品特写** → 使用 **参考图生视频（分镜图 + Flow 角色卡/产品参考，总上限 ≤3 项）**，实测构图保真接近 1:1 且人脸极稳。
3. **防反问与升频**：使用控制台一键生成的完整 Flow 对话指令（显式声明模式、模型、时长、比例、720p、数量 1）避免助手反复追问；满意后直接点 **1080p 高清重塑**（4s 720p 实测约 12 Credits ≈ 3 点/秒），且重塑还能顺带抹除极微弱的边角印记。

## 实证来源（Evidence）
- 项目《一口坠入桃韵奇境》Google Flow 全片 9 镜 1080p 实测（`v0.37.2–v0.37.3` 已同步至 `google-flow-veo.md`）。

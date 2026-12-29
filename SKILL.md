---
name: muse-video
description: "When the user asks to 策划/构思/设计/写脚本/画分镜 for a video project — e.g. '帮我策划一个广告创意' '这个产品演示视频怎么拍' '帮我写科幻短片的分镜脚本' '给我这个品牌TVC的美术方向'。Not for actual video rendering/compositing or AI image/video generation."
version: 0.39.0
author: Hermes Agent + 钱多多
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [video, creative, pre-production, storyboard, script, art-direction, filmmaking]
    related_skills: [hyperframes, comfyui, infographic-carousel]
---

# Muse Video — AI 视频前期策划引擎

> **定位**：产出 Creative Package（剧本 + 分镜 + 美术 + 提示词 + 编译交接包），由用户导入下游工具制作。
> **不做**：实际视频渲染、自动联网扣费执行。宪法原则与数据流见 `CONSTITUTION.md`。

## 路由决策树

```
用户请求视频相关创作
        │
        ├─ "帮我剪辑/加特效/加字幕" → 非本 Skill（可路由 HyperFrames，否则仅出分镜参考）
        ├─ "直接生成一个视频/图片" → 非本 Skill（视觉阶段可按需调用已配置 image_gen）
        └─ "帮我策划/设计/构思一个视频" → ✅ 激活本 Skill
                │
                ├─ 提供了参考视频？→ 触发 Phase 1 拉片拆解（references/pipelines/default.md）
                ├─ 提到具体案例/风格？→ 运行 `scripts/kb_search.py "<关键词>"` 匹配案例，再用 `--case <ID> --role <role>` 切片注入（索引见 `references/cases/INDEX.md`）
                ├─ 检测场景类型：
                │   studio-ad:      "广告/棚拍/TVC/品牌片"
                │   logo-animation: "LOGO/片头/品牌演绎/动画"
                │   product-demo:   "产品/演示/功能介绍/开箱"
                │   sci-fi:         "科幻/Cyberpunk/未来/赛博"
                │   custom:         无匹配 → 通用流程（新增见 references/scenes/_TEMPLATE.md）
                └─ 检测复杂度：1-2 场景无角色/催快 → fast-track；多场景/深度策划 → default
```

## 管线激活

### Default Pipeline（8+1 阶段，详见 `references/pipelines/default.md`）
1. **需求沟通**（Director）→ 比例/用途/场景/约束
2. **内容梳理**（Writer + Director）→ 故事、场景、角色设定
3. **视觉开发**（Art Director）→ 色调（含 `visual_cause`）、风格、场景构图
3.5 **风格定样**（条件性）→ 选生图模型（`references/image-gen-routing.md`）→ moodboard/资产确认
4. **脚本**（Writer → DP → Director）→ 对白、动作、镜头语言、时长
5. **声音方向**（Sound Designer）→ 配乐/音效/旁白与音频路线（`references/audio-gen-routing.md`）
6. **分镜**（Storyboard + VFX）→ 6/9 宫格分镜、询问生图与参考（`references/free-image-sources.md`），登记 `file_registry`
7. **组装+调优**（Director）→ `prompt_assembler.py` + HTML 分镜最终确认门禁
7.5 **模型编译**（Model Compiler）→ `references/model-compiler.md`（IR × `compilers/` × `channels/` × `providers/`），`validate_compilation.py` 干跑后导出控制台与交接包
8 **下游引导**（预留）→ 工具与通道引导（不执行）

**纪律**：每阶段 Director 审核 ≤2 轮；角色按需加载 `references/roles/<name>.md`。**Fast-Track**（`references/pipelines/fast-track.md`）合并 2+3+4，仅适用简单需求。

## 导出、校验与索引

- 知识检索与避坑 → `scripts/kb_search.py`（案例角色切片 / `references/capsules/INDEX.md` 实战胶囊 / `metadata/taxonomy.yaml` 规范词表）
- 导出与下游 → `scripts/export_html.py` · `scripts/export_handoff.py` · `scripts/export_xlsx.py` · `references/downstream-integration.md`（可选 `adapters/` 仅手动调用）
- 校验与自检 → `scripts/build_index.py --check --deps` ｜ `references/meta/verification-checklist.md`

---
name: muse-video
description: "When the user asks to 策划/构思/设计/写脚本/画分镜 for a video project — e.g. '帮我策划一个广告创意' '这个产品演示视频怎么拍' '帮我写科幻短片的分镜脚本' '给我这个品牌TVC的美术方向'。Not for actual video rendering/compositing or AI image/video generation."
version: 0.41.0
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
用户请求视频创作
  ├─ "帮我剪辑/加特效/加字幕" → 非本 Skill（可路由 HyperFrames）
  ├─ "直接生成视频/图片" → 非本 Skill（视觉阶段按需调已配 image_gen）
  ├─ 单模块专精（拉片/分镜灯光/连贯性/评审/编译）→ 可直入 `skills/INDEX.md` 子技能
  └─ "帮我策划/设计/构思视频" → ✅ 激活主控管线
        ├─ 有参考视频？→ Phase 1 拉片拆解（`references/pipelines/default.md`）
        ├─ 查案例/导演DNA/技法/避坑？→ `scripts/kb_search.py`（案例切片 / `--domain directors|craft|anti-cases|capsules`）
        ├─ 检测场景类型：
        │   studio-ad:       "广告/棚拍/TVC/品牌片"
        │   logo-animation:  "LOGO/片头/品牌演绎/动画"
        │   product-demo:    "产品/演示/功能介绍/开箱"
        │   sci-fi:          "科幻/Cyberpunk/未来/赛博"
        │   city-culture:    "城市/文旅/非遗/地标/城市形象"
        │   narrative-short: "短片/微电影/故事片/情感叙事"
        │   saas-launch:     "SaaS/发布会/AI工具/应用上线"
        │   custom:          无匹配 → 通用流程（`references/scenes/_TEMPLATE.md`）
        └─ 复杂度：1-2 场景无角色/催快 → fast-track；多场景/商业精做 → default
```

## 管线激活

### Default Pipeline（8+1 阶段，详见 `references/pipelines/default.md`）
1. **需求沟通**（Director）→ 比例/用途/场景/约束 + 制片可行性预估 + 导演 DNA 选型/混血（`references/directors/INDEX.md`）
2. **内容梳理**（Writer + Director）→ 故事、场景、角色设定
3. **视觉开发**（Art Director）→ 色调（`visual_cause`）、风格、空间合同与道具表
3.5 **风格定样**（条件性）→ 生图路由（`references/image-gen-routing.md`）→ moodboard/锚点资产确认
4. **脚本**（Writer → DP → Director）→ 对白、动作、镜头语言（`references/craft/INDEX.md`）
5. **声音与剪辑**（Sound Designer + Editor）→ 音频路线（`references/audio-gen-routing.md`）+ 节奏曲线与切点缓冲
6. **分镜与质检**（Storyboard + VFX + Continuity）→ 6/9 宫格分镜、物理连贯性审计、`scripts/lint_creative.py`、四席评审会（`references/pipelines/review-council.md`）
7. **组装+调优**（Director）→ `prompt_assembler.py` + HTML 分镜最终确认门禁
7.5 **模型编译**（Model Compiler）→ `references/model-compiler.md`（IR × `compilers/` × `channels/` × `providers/`），`validate_compilation.py` 干跑后导出控制台
8 **下游引导**（预留）→ 工具与通道引导（不执行）

**纪律**：每阶段 Director 审核 ≤2 轮；八角色按需加载 `references/roles/<name>.md`。**Fast-Track**（`references/pipelines/fast-track.md`）合并 2+3+4。

## 导出、校验与索引

- 检索 → `scripts/kb_search.py`（`references/directors/INDEX.md` · `references/cases/INDEX.md` · `references/cases/anti-cases/INDEX.md` · `references/craft/INDEX.md`）
- 导出 → `scripts/export_html.py` · `scripts/export_handoff.py` · `scripts/export_xlsx.py` · `scripts/build_gallery.py`
- 校验 → `scripts/lint_creative.py` ｜ `scripts/build_index.py --check --deps` ｜ `references/meta/verification-checklist.md`

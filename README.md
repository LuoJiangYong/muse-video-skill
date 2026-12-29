**简体中文** ｜ [English](README.en.md)

# Muse Video — 视频创作虚拟剧组引擎

产出一个视频开拍前需要的全部策划案：剧本、分镜、美术方向、提示词，并编译成下游视频模型可直接执行的调用指令与交互式一键复制交付控制台。**44 个分级标杆案例 × 16 份导演风格 DNA（支持混合创作）× 131 条电影技法原子配方 × 14 条失败经验与避坑指南 × 八角色虚拟剧组 × 四席多智能体评审会**，支持「一体化主控 + 5 个独立子技能」混合调用。

> Virtual film-crew engine for video creation — idea → script, storyboard, multi-director Style DNA mixing, continuity & 4-seat review council → zero-cost Animatic preview, multi-model interactive console & NLE handoffs. 44 graded cases × 16 Director DNAs × 131 craft recipes × 14 pitfall guides × 8-role crew.
>
> 状态：开发中 ｜ 通用 Agent Skills 格式（适配 Antigravity / Claude Code / Hermes 等任何支持 skills 的 AI Agent）

🎨 **[打开在线交互「Muse 灵感选片台」（筛选 DNA 混合创作 / 案例 / 工艺配方 → 一键导出开拍指令）→](https://luojiangyong.com/muse-video-skill/docs/gallery/index.html)** &nbsp;｜&nbsp; 🎬 **[实拍放映室 →](https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html)**

---

## 解决什么问题

| 痛点 | Muse Video 怎么做 |
|------|------------------|
| 有创意但不会写专业分镜脚本 | 好莱坞格式剧本 + 6/9 宫格分镜 + **零元离线 Animatic 动态预演** + 技术表 + **FCPXML / 剪映 / HyperFrames 剪辑交接工程**一键导出 |
| 想做某个风格但说不清楚 | **44 个分级标杆案例 + 16 份导演风格 DNA（支持混合创作）+ 131 条电影技法原子配方**——直接用「灵感选片台」勾选组合，说「韦斯·安德森构图 × 苹果节奏」比空泛描述快 10 倍，且自动做**去导演名物理光学转译**防风格漂移 |
| AI 写的剧本满嘴翻案腔、出片老翻车 | **零 LLM 确定性检查器（`lint_creative.py` 18 条规则）+ 四席多智能体评审会 + 14 条实战失败经验与避坑指南**，前置拦截「不是…而是…」AI 味、2D 漂移、轨道死胡同与越轴穿帮 |
| 策划案再好，下游模型用不起来 | Phase 7.5 多模型·多载体编译（通用 IR × 7 模型适配器 × 3 交付载体）+ **Phase 8 拍片复盘矩阵（`take_review.py`）**，科学分流「0 算力裁切 / 局部编辑 / 重生成」，不盲目烧积分 |
| 参考图满天飞、同一品牌多期画风割裂 | 参考图引用链 + 资产化（人物 / 产品 / 关键分镜 / 道具）+ **`brand-kits/` 品牌长期档案**（跨期锁定色板、默认 DNA 与红线禁区），配合 Nano Banana + Seedream 5.5 混编生图 |
| 知识库一大就撑爆 Agent 上下文 | 内置零依赖 **SQLite FTS5/BM25 本地检索引擎（`kb_search.py`）**，支持案例与导演 DNA **按角色切片注入**，单次读取节省 **70%–95% 上下文** |

---

## 怎么用

在任何支持 Agent Skills 的 AI Agent 中，直接自然语言开拍（或先在苹果美学 **[灵感选片台](https://luojiangyong.com/muse-video-skill/docs/gallery/index.html)** 勾选 DNA / 案例 / 品牌库一键复制开拍指令）：

```
帮我策划一支 45 秒新中式茶饮广告，70% 韦斯·安德森构图色彩 × 30% Apple 极简节奏，绑定 peach-oolong-tea 品牌档案，跑完四席评审后导出 Animatic 预演和 Google Flow 操作卡
```

```
帮我构思科幻短片的故事板，参考《银翼杀手 2049》巨物美学，筛 AI 可拍度 ≥4 星的分镜与布光配方
```

```
[单模块直入] 我已有定稿分镜 JSON，请直接调用 muse-review-council 做四席评审和去 AI 味检查，再导出 DaVinci/Final Cut 可导入的 FCPXML 与剪映时间轴
```

Agent 会自动通过本地 FTS5 检索匹配案例/导演 DNA/避坑指南 → 按角色切片注入 → 走全流程或独立子技能 → 导出 Animatic 预演、交付控制台与剪辑交接工程。

---

## 产出长什么样

| 组成 | 内容 |
|------|------|
| 剧本 | 场景 / 对白 / 动作 / 镜头语言（文学剧本 HTML 导出，Courier 标准格式） |
| 分镜 | 6/9 宫格分镜卡片：描述 / 机位 / 灯光 / 美术 / VFX / 生图 prompt / 引用素材数与输出路径；内置 **▶ Animatic 零元动态分镜预演播放器**（按镜时长轮播画面+字幕+声景+可选本地语音试听），并与交付控制台双向联动 |
| 美术方向 | 色调板（hex + 成因字段）+ 风格参考 + 场景构成 + 角色与产品锚点资产 |
| 提示词 | 每格分镜的 image_prompt（适配 Seedream 5.5 / Nano Banana 等）、全片 video prompt 素材 |
| 字幕层 | 文案（中 / 英 / 双语）× 字体族 × 位置——与画面 prompt 解耦，编译为烧录 spec |
| 音频路线 | 配乐 / 配音 / 音效的路线选择 + 生成 brief（解耦，不代生成） |
| 交付控制台 & 工程交接 | Phase 7.5 三层编译控制台（逐镜 API / WorkBuddy 任务书 / Google Flow 操作卡）+ Phase 8 拍片复盘 `take_review.py` + 剪辑软件工程交接（**FCPXML v1.10** / **剪映时间轴骨架** / **HyperFrames 合成清单**） |

完整成品示例见 [`assets/examples/`](assets/examples/)（科幻短片与棚拍广告 v0.42.0 全字段范本，含 **Animatic 动态分镜 / 三层交付控制台 / Excel / Phase 8 复盘与 FCPXML·剪映·HyperFrames NLE 交接**）。真实项目的完整实测与在线交互预览见下方「实测成片」与「项目实测」。

---

## 多模型 · 多载体编译矩阵（Phase 7.5）

- **上游生图混编适配**：**Google Nano Banana**（高保真中文包装与无水印人物/产品锚点资产）× **火山引擎 Seedream 5.5**（`doubao-seedream-5-5-261028`，支持多参考图注入的 16:9 批量分镜首帧）
- **下游视频模型适配器（7 套方言 × 3 大正交交付载体）**：

| 适配器 / 目标模型 | 主交付载体 | 核心编译能力 | 状态 |
|---|---|---|---|
| **Seedance 2.0 / 2.5**（火山方舟） | `api_bundle`（arkcli） | 六段式结构化 Prompt + 多模态引用槽位 + Token/成本估算 | ✅ 实测 (2.0) / 📄 文档核实 (2.5) |
| **Google Flow (Omni 1.2 Flash / Veo 3.1)** | `studio_runbook` + API 双轨 | Step 0 批量拖库 + 纯首帧锁定/参考图兜底互斥策略 + 720p→1080p 升频 + 缩略图/路径一键复制 | ✅ 实测 (Flow Web) / 📄 文档核实 (API) |
| **Sand.ai MAGI-2** | `api_bundle`（REST / Ark 兼容） | 两步资产上传（`/v1/assets`）+ 4/8/16s 离散时长与原生音画控制 | 📄 文档核实（API 探活已通） |
| **可灵 Kling**（2.5 / 3.0 / Omni / 4.0） | `api_bundle`（REST JSON） | 多图主体参考 + 结构化 `camera_control` JSON 运镜参数 | 📄 文档核实 |
| **阿里通义万相 Wan**（2.6 / 2.7+） | `api_bundle`（DashScope） | I2V / R2V 自动子路由 + `characterN` 标签 + Multi-Shot 多镜叙事 | 📄 文档核实 |
| **MiniMax 海螺 Hailuo** | `api_bundle`（REST JSON） | 15 项官方方括号运镜语法 + 1080P=6s 硬校验 + S2V 主体参考分流 | 📄 文档核实 |
| **通用执行 Agent**（WorkBuddy / OpenClaw） | `agent_handoff`（分场任务书） | 运动优先 Prompt + 优先级通道声明 + 实机绝对路径与落盘命名契约 | ✅ 实测 |

> 完整编译器注册表与三载体规范 → [`references/compilers/INDEX.md`](references/compilers/INDEX.md) ｜ 执行通道矩阵 → [`references/providers/INDEX.md`](references/providers/INDEX.md)

### 下游执行通道选型：官方直连 vs 聚合 API / 算力平台

Muse Video 保持**非独家、技术中立**——交付控制台默认使用**官方直连**，并支持一键切换至已实测聚合/算力通道或自定义 Endpoint：

| 执行通道 | 定位与核心优势 | 接入方式与典型代表 |
|---|---|---|
| **官方直连**（默认一等） | 生产精出与企业合规；零中间跳、原生全参数、SLA 明确 | 原生 Key / CLI / Web：火山方舟、阿里百炼、可灵、Sand.ai、Google Flow、MiniMax |
| **统一聚合 / Remote MCP** | 单一 Key 试跑多模型、Agent 直连；免多平台开号、跨模型快比对 | 单一 Key 或 `mcpServers`：通过 [QA 实测](docs/PROVIDER_QA_BENCHMARK.md) 的生态聚合平台（[见生态区](#生态与赞助合作伙伴)） |
| **AI 算力 / 兼容中转** | 预算敏感、批量跑分镜草稿与压测；统一异步协议、阶梯计费 | 兼容 OpenAI/视频协议：通过 [QA 实测](docs/PROVIDER_QA_BENCHMARK.md) 的生态算力平台（[见生态区](#生态与赞助合作伙伴)） |
| **自定义网关**（开源内置） | 自建代理、私有部署或任意未内置兼容网关；默认 `--dry-run` | `MUSE_BASE_URL` + `MUSE_API_KEY`：内置 [`custom_openai.py`](adapters/providers/custom_openai.py) |
| **Web / 桌面 Agent / 本地** | 可视化精调、桌面 Agent 批跑或零云端 API 费用 | 操作卡 / 任务书 / 本地：Google Flow、WorkBuddy、ComfyUI + HyperFrames |

---

## 实测成片

> 🎬 **[打开在线实拍放映室（4 镜 1080p 有声 MP4 播放 + 交互交付物一键直达）→](https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html)**
> 下方为静音循环 GIF 预览，点击任意画面进入放映室播放有声原片，或点击下方直链打开 MP4。

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#peach-s1-p2">
        <img src="docs/images/renders-04-peach-s1-p2.gif" alt="桃韵奇境 S1·镜头2 追桃低机位跟拍" width="100%">
      </a>
      <br>
      <b>🆕 桃韵奇境 · S1 镜头 2 — 追桃低机位跟拍</b>（Google Flow 1080p 立体声）<br>
      <sub>Nano Banana 角色三视图 + Seedream 5.5 首帧 → Flow 高清重塑 · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#peach-s1-p2">▶ 放映室</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/renders/s1/shot_p2.mp4">MP4 原片</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html#shot-S02">控制台 #S02</a></sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s1-p3">
        <img src="docs/images/renders-01-s1-p3.gif" alt="广东省拖 S1·镜头3 棚拍微距" width="100%">
      </a>
      <br>
      <b>广东省拖 · S1 镜头 3 — 棚拍微距</b>（Seedance 2.0）<br>
      <sub>红色人字拖的琉璃质感与琥珀棚拍光 · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s1-p3">▶ 放映室</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s1/shot_p3.mp4">MP4 原片</a></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s2-p5">
        <img src="docs/images/renders-02-s2-p5.gif" alt="广东省拖 S2·镜头5 设计呈现" width="100%">
      </a>
      <br>
      <b>广东省拖 · S2 镜头 5 — 设计呈现</b>（Seedance 2.0 · 含立体声）<br>
      <sub>技术图纸上的红 / 白 / 绿三色设计稿 · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s2-p5">▶ 放映室</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s2/shot_p5.mp4">MP4 原片</a></sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s3-p10">
        <img src="docs/images/renders-03-s3-p10.gif" alt="广东省拖 S3·镜头10 海边微距" width="100%">
      </a>
      <br>
      <b>广东省拖 · S3 镜头 10 — 海边微距</b>（Seedance 2.0 · 含立体声）<br>
      <sub>金色时刻逆光与砂砾质感 · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s3-p10">▶ 放映室</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s3/shot_p10.mp4">MP4 原片</a></sub>
    </td>
  </tr>
</table>

---

## 项目实测

### 案例一 · 多模型交付控制台实测：《一口坠入桃韵奇境》（46s · 9 镜）

> **生图混编**：Nano Banana 角色三视图 & 中文瓶身 + Seedream 5.5 批量 9 镜首帧 → **下游编译**：Google Flow 操作卡 + WorkBuddy 任务书 + 双向联动分镜板。
> 🔗 **在线交互直达**：[▶ 实拍成片 S1·P2](https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#peach-s1-p2) ｜ [🚀 打开交互交付控制台](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html) ｜ [🖼 打开 3×3 分镜板](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/storyboard.html) ｜ [📖 文学剧本](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/script-literary.html)

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/storyboard.html">
        <img src="docs/images/peach-01-storyboard.jpg" alt="桃韵奇境 3×3 分镜板" width="100%">
      </a>
      <br>
      <b>01 · 3×3 分镜板（与控制台双向联动）</b><br>
      <sub>顶部汇总 12 张关联素材与实时出片进度，每镜可一键直达控制台对应镜头</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html">
        <img src="docs/images/peach-02-console-flow-drawer.jpg" alt="交付控制台总览与 Step 0 全局参考抽屉" width="100%">
      </a>
      <br>
      <b>02 · 交付控制台总览 + Step 0 资产抽屉</b><br>
      <sub>本机根路径实时重写、三级一键复制（全片/清单/单镜）与全局锚点调用统计</sub>
    </td>
  </tr>
</table>

<details>
<summary>展开查看控制台其余 3 个视图（Flow 逐镜操作卡 / API·CLI 详单 / WorkBuddy 分场任务书）</summary>

<table>
  <tr>
    <td width="33%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html">
        <img src="docs/images/peach-03-console-flow-cards.jpg" alt="Google Flow 逐镜操作卡" width="100%">
      </a>
      <br>
      <b>03 · Flow 逐镜操作卡（Tab 3）</b><br>
      <sub>内嵌分镜预览条、Start Frame / Ingredients 缩略图与一键复制路径/指令</sub>
    </td>
    <td width="33%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html">
        <img src="docs/images/peach-04-console-shots-api.jpg" alt="逐镜详单与 API/CLI 视图" width="100%">
      </a>
      <br>
      <b>04 · 逐镜详单 &amp; API/CLI（Tab 1）</b><br>
      <sub>9 镜折叠总览、执行通道切换、槽位上限徽标、出片勾选与质量门评级</sub>
    </td>
    <td width="33%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html">
        <img src="docs/images/peach-05-console-agent-handoff.jpg" alt="通用 Agent 一键任务书 WorkBuddy" width="100%">
      </a>
      <br>
      <b>05 · WorkBuddy 任务书（Tab 2）</b><br>
      <sub>按场次自动拆分的可粘贴 Markdown 任务书，内嵌绝对路径与落盘命名契约</sub>
    </td>
  </tr>
</table>

</details>

### 案例二 · 完整 8+1 管线与 Seedance 2.0 实拍闭环：《把广东省拖拍成奢侈品大片》（90s · 19 镜）

> 从 80 帧参考视频拉片拆解（Phase 1）到 Seedance 2.0 编译与实拍成片全流程产出。
> 🔗 **在线交互直达**：[▶ 实拍成片 (3 镜)](https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s1-p3) ｜ [🖼 19 镜分镜板](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/storyboard.html) ｜ [🎞 80 帧拉片拆解](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/reference/shotlist_v1.html) ｜ [⚡ Seedance 编译](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/compilation-preview.html) ｜ [📖 文学剧本](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/script-literary.html)

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/storyboard.html">
        <img src="docs/images/gallery-01-storyboard-overview.jpg" alt="分镜总览" width="100%">
      </a>
      <br>
      <b>01 · 19 镜 3×3 分镜总览</b><br>
      <sub>每格携带画面 / 描述 / 字幕 / 机位 / VFX / 审核状态，点击打开完整页面</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/reference/shotlist_v1.html">
        <img src="docs/images/gallery-06-reference-deconstruction.jpg" alt="参考视频拆解" width="100%">
      </a>
      <br>
      <b>02 · 80 帧参考视频拉片拆解（Phase 1）</b><br>
      <sub>逐镜拆解镜头 / 光影 / 运镜 / 节奏 / 声音 / 字幕 / 技法并注入后续角色</sub>
    </td>
  </tr>
</table>

<details>
<summary>展开查看该案例其余 4 张实测截图（分镜中段 / Seedance 编译预览 / 文学剧本 / 双封面）</summary>

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/storyboard.html">
        <img src="docs/images/gallery-02-storyboard-panels.jpg" alt="分镜中段" width="100%">
      </a>
      <br>
      <b>03 · 分镜中段</b> — <sub>微距 / 人物 / 街景多类型镜头延续</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/compilation-preview.html">
        <img src="docs/images/gallery-03-compilation-preview.jpg" alt="Seedance 2.0 编译预览" width="100%">
      </a>
      <br>
      <b>04 · Seedance 2.0 编译预览</b> — <sub>六段式 Prompt / 多模态引用 / arkcli 与成本估算</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/script-literary.html">
        <img src="docs/images/gallery-04-script-literary.jpg" alt="文学剧本" width="100%">
      </a>
      <br>
      <b>05 · 文学剧本</b> — <sub>好莱坞 Courier 标准格式：标题页 + 场景与旁白</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/gallery-05-covers.jpg" alt="成片封面" width="100%">
      <br>
      <b>06 · 成片双封面</b> — <sub>Seedream 生成的竖版 / 横版双封面</sub>
    </td>
  </tr>
</table>

</details>

---

## 生态与赞助合作伙伴

> **中立与实测声明**：Muse Video 始终保持**非独家、技术中立**，官方直连（火山方舟 / 阿里百炼 / 可灵 / Sand.ai / Google Flow 等）永久作为默认一等通道。本项目生态赞助位严格限制在 **2–3 席以内**，所有第三方聚合 API / 算力平台在正式上架推荐位及交付控制台可选通道前，**必须通过 [Muse QA Benchmark](docs/PROVIDER_QA_BENCHMARK.md) 5 项实测验收（≥ 80 分且 0 条红线）**；如后续出现稳定性或退费透明度下降，项目方保留随时下架权。

### 已实测生态合作通道（QA Verified · Sponsored）

<table>
<tr><th>平台</th><th>定位与覆盖模型</th><th>实测验收</th><th>社区权益与接入</th></tr>
<tr>
<td align="center"><a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_zh"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/sponsors/hiapi-logo-dark.svg">
    <img src="docs/images/sponsors/hiapi-logo-light.svg" width="110" alt="HiAPI 标志">
  </picture></a><br><sub>Sponsored</sub></td>
<td>多模态聚合 API：一个 Key 调用 Seedance 2.6/2.5、Kling 4.5、Veo 3.1、Wan 3.0、MiniMax H3、HappyWan、PixVerse V7、Seedream 5.5</td>
<td>✅ <b>89 / 100</b>（<code>2026-12-25</code>）<br><sub>0 红线 · 真 1080p 零水印 · 5/5 失败自动退费</sub></td>
<td>注册送 200 积分，专属链接首充多送 5%（最高 &#36;5） · <a href="references/providers/hiapi.md"><code>--provider hiapi</code></a></td>
</tr>
</table>

<a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_zh"><img src="docs/images/sponsors/hiapi-banner-zh.png" width="100%" alt="HiAPI"></a>

<details>
<summary>展开查看 HiAPI 完整介绍、各档模型参考单价与 Muse Video 专属福利</summary>

<table>
<tr>
<td align="center" valign="middle" width="22%">
  <a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_zh"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/sponsors/hiapi-logo-dark.svg">
    <img src="docs/images/sponsors/hiapi-logo-light.svg" width="150" alt="HiAPI 标志">
  </picture></a><br>
  <a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_zh"><b>HiAPI</b></a>
</td>
<td>
  <p><b>HiAPI｜分镜定稿后，一个 Key 出分镜图、跑视频、配声音</b></p>
  <p>八角色剧组把分镜写完，剩下的出图、出片、配声音，不用逐家开号充值。HiAPI 一个 Key 覆盖 150+ 模型，同一个镜头可以换几个模型各跑一版，挑最好的留下：</p>
  <ul>
    <li><b>📝 写剧本、拆分镜</b>：Claude、GPT、Gemini、DeepSeek 等文本模型</li>
    <li><b>🎨 出分镜图、角色图</b>：Seedream 5.5（&#36;0.0156/张起）、Nano Banana 3（&#36;0.0286/张起）、GPT Image 2.6（&#36;0.017/张起）</li>
    <li><b>⚡ 低价试镜头</b>：Wan 3.0（&#36;0.025/秒起）、HappyWan（&#36;0.031/秒起）、PixVerse V7（&#36;0.0355/秒起）、MiniMax H3 Lite（&#36;0.0358/秒起）</li>
    <li><b>🎬 正式出片</b>：Seedance 2.6 Flash（&#36;0.0577/秒起）、Kling 4.5 Preview（&#36;0.0631/秒起）、Veo 3.1 Lite（&#36;0.06/秒起）、Seedance 2.6（&#36;0.361/秒起，最高 4K）</li>
    <li><b>🎵 配乐、音效、配音</b>：MiniMax Music 3（&#36;0.0026/秒）、ElevenLabs 音效（&#36;0.0029/秒）与多款配音模型</li>
  </ul>
  <p><b>按量付费，没有月费；任务失败，预扣的费用自动退回。</b>Muse Video 适配器支持 <a href="references/providers/hiapi.md"><code>--provider hiapi</code></a>，可直接跑 Seedream 5.5 分镜图和 45 个视频模型 ID；默认只预检、不扣费，确认后再加 <code>--execute</code>。</p>
  <p>🎁 <b>Muse Video 专属福利</b>：通过专属链接注册，除新用户都有的 <b>200 积分</b>外，首充<b>再多送 5%</b>（最高送 &#36;5），可与官网当期充值活动叠加。</p>
  <p><a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_zh"><b>体验 HiAPI →</b></a></p>
</td>
</tr>
</table>

</details>

- **开箱体验自定义通道**：交付控制台已原生支持「官方直连 / 已实测通道 / 自定义兼容 Endpoint + Remote MCP」一键切换，并附可选外置执行器 [`adapters/runner.py`](adapters/README.md)（默认 `--dry-run` 零费用预检，支持 `--resume` 防重复扣费）。
- **面向平台合作方**：欢迎查阅 [`docs/ADAPTER_SPEC.md`](docs/ADAPTER_SPEC.md) 与 [`CONTRIBUTING.md`](CONTRIBUTING.md)，按标准合约提交低侵入的执行适配器 PR。

---

## 工作流

```
用户描述想法（或在「灵感选片台」一键导出开拍指令 / 调用 skills/ 单模块独立子技能直入）
    │
    ├─ 路由决策树 → 判场景类型（7 种商业/美学模板 + 自定义）、绑定品牌档案（brand-kits/）与导演 DNA 混合创作
    ├─ 本地 FTS5 引擎（kb_search.py）→ 按角色切片召回 44 案例 + 16 导演 DNA + 131 工艺配方 + 14 避坑指南（省 70–95% 上下文）
    ├─ Phase 1–7 策划与质检（八角色协同 → 零 LLM Linter 18 规则 → 四席评审会仲裁 → HTML Animatic 零元动态预演锁定）
    ├─ Phase 7.5 多模型编译（7 模型方言 × 3 载体 × 多执行通道交互交付控制台）
    └─ Phase 8 拍片复盘与交接（take_review.py 省算力修片矩阵 → FCPXML / 剪映骨架 / HyperFrames 合成清单）
```

- **八角色虚拟剧组**：Director（导演兼制片预估）/ Writer（编剧）/ DP（摄影）/ Art Director（美术）/ VFX（特效）/ Sound Designer（声音）/ **Continuity Supervisor（场记与连续性总监）** / **Editor（剪辑节奏指导）**——每角色独立文档，按需加载
- **四席多智能体评审会（[`review-council.md`](references/pipelines/review-council.md)）**：品牌导演 / DP 调度 / 连贯性物理 / 反套路工艺四席并行或分步审片，配合零 LLM 检查器 `scripts/lint_creative.py`（覆盖反 AI 味、2D 漂移、物理拓扑、导演 DNA 禁拍运镜与品牌禁区共 18 条规则），P0 问题清零方可放行至 Phase 7
- **混合模式独立子技能（[`skills/INDEX.md`](skills/INDEX.md)）**：除主控 `SKILL.md` 一体化全流程外，提供 5 个薄封装独立子技能（`muse-deconstruct` 拉片 / `muse-storyboard-dp` 分镜与灯光 / `muse-continuity` 物理与连贯性审计 / `muse-review-council` 四席评审 / `muse-compiler` 多模型编译）
- **两条管线**：Default（Phase 1–8 全生命周期闭环：前期策划 → Animatic 预演 → 多模型编译 → 拍片复盘与 NLE 交接）/ Fast-Track（合并阶段，简单需求一稿过）
- **七种场景模板**：棚拍广告 / 产品演示 / LOGO 演绎 / 科幻设定 / **城市文旅非遗** / **叙事短片微电影** / **SaaS·AI 发布会**——可扩展自定义

**不做**：视频渲染/合成、自动扣费执行——本 Skill 产出策划案、Animatic 预演、调用指令、修片诊断与 NLE 工程交接包，实际视频生成与成片剪辑交给下游工具（Seedance / MAGI-2 / 可灵 / 通义万相 / MiniMax / Google Flow·Veo / WorkBuddy / Final Cut Pro / DaVinci Resolve / 剪映 / HyperFrames / ComfyUI 等）。

---

## 门禁 / 确认环节

| 触发点 | 你的动作 | 默认 |
|--------|---------|------|
| Phase 3.5 风格定样与资产门禁 | 看图确认色调/风格方向，决定关键资产（人物/产品）生成范围 | 先出候选清单再询问；无 image_gen 时跳过 |
| Phase 6 质检、拓扑与四席评审 | 决定是否生成分镜图；运行 `lint_creative.py` + 场记物理拓扑预审 + 四席评审会 | P0 阻塞项必须清零方可进入 Phase 7 |
| Phase 7 HTML 分镜 + Animatic 预演 | **唯一最终锁定关卡**：点击「▶ 动态预演」0 元验收全片节奏与字幕，确认即锁定 | 逐项核对后确认 |
| Phase 7.5 编译交付控制台 | 选定目标模型、载体与执行通道 → `validate_compilation.py` 干跑 → 交互控制台二次确认 | 导出控制台 HTML + 可复制交接包 |
| Phase 8 拍片复盘与 NLE 交接 | 回填 `renders/take-log.csv` → `take_review.py --diagnose` 分流裁切/修片 → 导出 NLE 工程 | 输出修片行动单 + FCPXML / 剪映 / HyperFrames |

---

## 案例库 2.0、导演风格 DNA 与避坑指南

<a href="https://luojiangyong.com/muse-video-skill/docs/gallery/index.html">
  <img src="docs/images/gallery-inspiration-hub.jpg" alt="Muse Video 苹果美学离线灵感选片台" width="100%">
</a>

<sub>🎨 <b>点击上图打开在线交互「Muse 灵感选片台」</b>（苹果极简风格 · 支持深空黑切换 · 自由组合品牌档案 + 多导演 DNA 混合创作 + 标杆案例 + 电影技法配方，一键导出开拍指令与 Reference Brief JSON）</sub>

- **44 个分级标杆案例（`T1 逐帧实证` / `T2 实片分析` / `T3 资料综述`）**：覆盖全部 7 大场景模板，含 AI 可拍度评级（1–5★）与六组受控规范技法交叉索引（叙事 / 镜头 / 色彩美术 / 特效 / 声音 / 创意广告）：

| 类型 | 数量 | 代表 |
|------|------|------|
| 商业广告 | 31 | 《桃韵奇境》(T1) / 《广东省拖》(T1) / Prada《卡瓦尔坎蒂城堡》/ 陈可辛《三分钟》/ Linear 发布片 / Apple 1984 / Guinness Surfer |
| 电影 | 4 | 银翼杀手 2049 / 花样年华 / 流浪地球 / 环太平洋 |
| LOGO 演绎 | 3 | NIO 十周年 / Apple Event 合集 / Pixar Luxo Jr. |
| 短片 | 2 | ACHROMA / Cosmos Laundromat |
| 其他 | 4 | Piper（动画）/ Koyaanisqatsi（纪录片）/ Machine Hallucination（实验）/ The One Moment（MV） |

- **16 份导演风格 DNA 活体档案（[`references/directors/INDEX.md`](references/directors/INDEX.md)）**：预置商业流派（`apple-marcom` / `wieden-kennedy` / `luxury-maison` / `spike-jonze` / `jonathan-glazer`）、大师 DNA（`wes-anderson` / `denis-villeneuve` / `wong-kar-wai` / `david-fincher` / `christopher-nolan` / `ridley-scott`）、东方美学（`zhang-yimou` / `hou-hsiao-hsien` / `oriental-neo-craft`）与动态美学（`makoto-shinkai` / `satoshi-kon`）；支持**按角色切片注入、去导演名物理光学转译、多风格按角色混合创作**，并可通过 `muse-deconstruct` 拉片持续增量扩容。
- **14 条失败经验与避坑指南（[`references/cases/anti-cases/INDEX.md`](references/cases/anti-cases/INDEX.md) · [`references/capsules/INDEX.md`](references/capsules/INDEX.md)）**：含 6 例真实翻车前后对照（轨道死胡同、脏参考污染、2D 漂移、光流锁死、越轴/拧盖穿帮、AI 翻案腔）+ 8 条实战避坑胶囊，与 Linter 规则联动拦截。
- **跨期品牌长期档案库（[`references/brand-kits/INDEX.md`](references/brand-kits/INDEX.md)）**：沉淀品牌锁定色板（60-30-10）、默认导演 DNA 混合配方、Logo/包装保护区与禁用文案/视觉红线（预置新中式茶饮 `peach-oolong-tea` 与极简 SaaS `minimalist-tech-saas` 两套样板），跨期做同品牌新一期广告时一键沿用并由 `BRAND-001/002` 自动守门。

> 🎨 **[在线交互选片台（苹果美学单页 · 自由组合品牌档案 + 导演 DNA 混合创作 + 案例 + 工艺配方，一键导出开拍指令）→](https://luojiangyong.com/muse-video-skill/docs/gallery/index.html)**
>
> 完整案例索引 → [`references/cases/INDEX.md`](references/cases/INDEX.md) ｜ 导演 DNA → [`references/directors/INDEX.md`](references/directors/INDEX.md) ｜ 品牌档案库 → [`references/brand-kits/INDEX.md`](references/brand-kits/INDEX.md) ｜ 电影技法原子库（131 配方）→ [`references/craft/INDEX.md`](references/craft/INDEX.md) ｜ 失败经验案例 → [`references/cases/anti-cases/INDEX.md`](references/cases/anti-cases/INDEX.md) ｜ 实战避坑胶囊 → [`references/capsules/INDEX.md`](references/capsules/INDEX.md)

---

## 目录结构

```
muse-video-skill/
├── SKILL.md                    ← 路由中枢（入口）
├── CONSTITUTION.md             ← 设计宪法（5 条原则 + 数据流 + 禁止模式）
├── CONTRIBUTING.md             ← 贡献与合作方适配器 PR 指南
├── README.md / README.en.md    ← 项目页（中文 / English）
├── LICENSE                     ← MIT
├── .github/                    ← CI 质量门（语法 / 索引 / 契约 / 适配器安全单测）+ PR 模板
├── docs/                       ← 实测画廊 + Pages 在线预览 + 交互选片台（docs/gallery/）+ ADAPTER_SPEC + QA Benchmark
├── references/                 ← 领域知识（按需加载）
│   ├── directors/              ← 16 份导演风格 DNA 活体档案 + 自动索引（支持按角色切片与多风格混合创作）
│   ├── brand-kits/             ← 品牌长期视觉与语气档案 + 自动索引（跨期复用色板/DNA/红线禁区）
│   ├── cases/                  ← 44 标杆案例（T1/T2/T3 分级 + AI 可拍度 + 导演 DNA 关联）+ anti-cases/ 失败经验案例库
│   ├── craft/                  ← 电影技法原子库（60 分镜 + 25 布光 + 30 调色 + 12 钩子 + 4 节奏骨架 + 轴线/运镜/表演指南）
│   ├── capsules/               ← 8 条实战避坑经验胶囊 + 自动索引（拓扑预审/参考图隔离/Flow·Seedream 实测法则）
│   ├── compilers/              ← 7 套视频模型方言适配器 + 自动索引（Seedance/MAGI-2/Kling/Wan/MiniMax/Flow·Veo/Agent）
│   ├── channels/               ← 3 大正交交付载体规范（api_bundle / studio_runbook / agent_handoff）
│   ├── providers/              ← 下游执行通道声明层（official / custom-openai / 已实测聚合与算力平台 + 自动索引）
│   ├── roles/                  ← 8 角色文档（含场记连贯性总监 & 剪辑节奏指导）
│   ├── scenes/                 ← 7 场景模板（含城市文旅 / 叙事短片 / SaaS 发布会）+ 新场景模板
│   ├── pipelines/              ← 3 管线协议（default / fast-track / 四席多智能体评审会 review-council）
│   └── media/ · meta/ · *.md   ← 生图路由 / Phase 8 修片决策矩阵 / 反 AI 味红线 / 验证清单 / 编译中枢
├── skills/                     ← 混合模式 5 个独立子技能（拉片 / 分镜灯光 / 连贯性 / 评审会 / 编译器）+ 自动索引
├── scripts/                    ← 15 个确定性脚本（FTS5 检索 / 零 LLM Linter / Animatic 分镜 / FCPXML·剪映·HF 交接 / Phase 8 复盘 / 选片台）
├── adapters/                   ← 可选外置执行器（默认 --dry-run，幂等断点续传 + 标准合约单测，Skill 不自动调用）
├── assets/
│   ├── schemas/                ← Project State JSON Schema（角色间唯一接口）
│   ├── templates/              ← 剧本 / 分镜 / 导出模板（4 种导出格式）
│   └── examples/               ← 2 个全流程示例（含成品导出）
└── metadata/                   ← taxonomy.yaml（92 规范技法本体）/ fields.yaml / phase_gates.yaml / CHANGELOG
```

---

## 安装

本 Skill 采用通用 Agent Skills 格式（`SKILL.md`），任何支持 skills 的 AI Agent 均可装载。

**方式一 · 克隆（总是最新，推荐配合软链接/Junction 以仓库为唯一真源）：**

```bash
git clone https://github.com/LuoJiangYong/muse-video-skill.git
# 1) 一体化全流程主控（推荐）：将仓库根目录链接至 Agent skills 目录：
#   Antigravity  → ~/.gemini/config/skills/muse-video/
#   Claude Code  → ~/.claude/skills/muse-video/
#   Hermes Agent → ~/.hermes/skills/creative/muse-video/
#
# 2) Hybrid 独立子技能（可选）：亦可将 skills/muse-<name>/ 单独挂载，按需直入拉片/分镜/连贯性/评审/编译模块（见 skills/INDEX.md）
```

**方式二 · Hermes Skills Hub：**

```bash
hermes skills install muse-video-skill
```

---

## 开发自检

```bash
python scripts/build_index.py --check --deps   # 全仓 9 份 INDEX（44 案例 / 16 DNA / 品牌库 / 14 避坑指南 / 131 工艺 / 5 子技能等）与死链检查
python scripts/build_gallery.py --check        # 静态离线交互选片台（docs/gallery/index.html）编译校验
python scripts/kb_search.py --domain directors "对称 粉彩"                # 检索导演风格 DNA 档案
python scripts/kb_search.py --director wes-anderson --role dp             # 按角色切片读取导演 DNA（省 70%+ 上下文）
python scripts/kb_search.py --domain brand-kits "茶饮"                    # 检索跨期复用品牌视觉与语气档案
python scripts/kb_search.py --domain craft --sub shot "逆光 饮料" --ai-min 4  # 检索高 AI 可拍性电影分镜配方
python scripts/kb_search.py --domain anti-cases "轨道 死胡同"              # 检索真实 AI 翻车失败经验与避坑指南
python scripts/lint_creative.py --input <project-state.json>              # 零 LLM 反 AI 味、物理风险、导演 DNA 与品牌红线检查
python scripts/take_review.py --init --input <project-state.json>         # Phase 8 初始化 renders/take-log.csv 拍片复盘表
python scripts/export_handoff.py --input <project-state.json> --out-dir exports/ --format nle  # 导出 FCPXML / 剪映骨架 / HyperFrames 清单
python scripts/inventory.py --json             # 文件级盘点（按角色分类）
python scripts/validate_state.py --input <project-state.json> --phase 7   # 阶段门禁校验
python scripts/validate_compilation.py --input <project-state.json>       # Phase 7.5 编译干跑校验
python -m unittest discover -s scripts/tests -v                           # 全量单测（v0.39–v0.42 全部能力）
python -m unittest discover -s adapters/tests -v                          # 适配器合约与静态安全检查（零外网）
python -m compileall -q scripts adapters                                  # 全脚本与适配器可编译
```

---

## 来源与致谢

案例库收录的影视作品与广告均标注作品与创作者，技法拆解仅用于学习研究；商标与影像版权归各自权利人所有。

---

## 许可证

[MIT](LICENSE) © 2026 Jiang Yong Luo

---

## 版本

[v0.42.0](metadata/CHANGELOG.md) — 动态分镜预演（Animatic）、Phase 8 拍片复盘与局部修复闭环、剪辑软件工程交接与品牌长期记忆档案（零元离线 Animatic 预演播放器 + `take_review.py` 修片决策诊断 + FCPXML v1.10 / 剪映时间轴骨架 / HyperFrames 清单导出 + `references/brand-kits/` 跨期品牌库与 `BRAND-001/002` Linter 守门）；44 分级案例 × 16 导演 DNA × 131 工艺配方 × 8 角色四席评审会 × 5 混合子技能 × 三层正交交付控制台。

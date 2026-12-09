# 交付载体：Web 创作台操作卡（`studio_runbook`）

> **定位**：面向无公开 API 或创作者偏好在浏览器端精调的 AI 视频创作工作台——典型代表：**Google Flow**（Ingredients + Frames + SceneBuilder），同样适用于即梦 Web、可灵 Web、海螺 Web。
> **核心理念**：不强行拼凑无意义的 `curl`；按**网页真实点击动线**编排「资产上传表 → 逐镜操作卡 → 时间轴衔接卡」，每条路径和 Prompt 均可一键复制。

---

## 1. 三段式网页操作动线

### Step 0 · 资产批量入库（Asset Drawer / Library）
在所有镜头开始前，汇总本片/本场需上传至工作台资产库的本地文件：
- **纯 Web 沙盒最佳实践（实测）**：浏览器端工作台（如 Google Flow）的对话助手无法直接读取本地磁盘路径，推荐打开 `frames/` 目录**一次性全选全部参考图与分镜首帧，直接拖拽至画布/「库」完成入库**，后续逐镜只需从库内引用；
- 去重后的全局资产列表（优先 `asset.is_canonical: true`），每项显示：**缩略图 + 逻辑命名（如 `char_01` / `prod_bottle`）+ 槽位分类 + 完整本机绝对路径 + 「📋 复制路径」按钮**；
- 单图补传技巧（Windows）：在浏览器弹出的系统「打开文件」对话框中，直接 `Ctrl+V` 粘贴复制的绝对路径并回车，即可秒选文件，无需逐级翻目录。

### Step 1..N · 逐镜操作卡（Shot Cards）
每张卡片写入 `shots[].execution`（`format: "studio_guide"`）并在 HTML/Markdown 中渲染以下固定块：
1. **模式选择与零反问对话指令（Flow 实测最佳实践）**：
   - Google Flow 实测：**「首帧图生视频」不支持同时绑定角色卡/额外参考图**；而 **Omni 1.2 Flash「参考图生视频」** 在同时附加 `分镜图 + 角色卡 (+ 产品图)`（总附图数 ≤ 3 项）时，既能近 1:1 锁定分镜构图又能保持角色/产品一致；
   - 卡片默认提供 **「📋 复制 Flow 对话指令」**（自动拼接模式、模型、构图锁定、时长、比例、720p、数量 1 个 + 英文 Prompt，贴入右侧对话助手直接执行不触发反问），同时保留 **「📋 仅复制纯英文 Prompt」** 供传统表单使用；
2. **分辨率与高清重塑**：Omni 1.2 Flash 对话生成 720p（实测 3 Credits/秒，4s=12 点），成片后在下载菜单直接选 **`1080p 已高清重塑`** 落盘；
2. **首帧 / 尾帧路径**：直接给出本机绝对路径 + 「📋 复制路径」；
3. **勾选的 Ingredients / 参考图**（按优先级排序，严格遵守平台上限，如 Flow ≤3 张，溢出项单独注明）；
4. **面板参数**：比例（16:9 / 9:16）、时长（4s / 6s / 8s）、音频开关（原生音频 / 静音）；
5. **一键复制 Prompt 框**：单按钮一键复制到剪贴板，零多余标记；
6. **下载落盘建议**：推荐下载后重命名为 `shot_p<N>.mp4` 并归档至 `renders/s<scene>/`；
7. **本地进度勾选框**：HTML 端用 `localStorage` 记住已完成镜头。

### Step 末尾 · 时间轴拼装卡（如 Google Flow SceneBuilder）
读取 `model_compilation.shot_chain`，逐段给出衔接动作：
- **Hard Cut**：独立生成后在 SceneBuilder / HyperFrames / 剪映直接拼接；
- **Extend**：直接在上一条生成的片段末尾点 `Extend` 延长，附延长段 Prompt；
- **Jump To**：在 SceneBuilder 使用 `Jump To` 衔接下一场景，附过渡指令。

---

## 2. Schema 写入约定

```jsonc
"execution": {
  "format": "studio_guide",
  "upload_steps": [
    "打开 Google Flow → 新建项目 → Ingredients 抽屉上传：D:\\...\\ref_poster.jpg"
  ],
  "command_or_payload": "模式：Frames to Video\nStart Frame：D:\\...\\storyboard_p1.png\nIngredients：ref_slipper_appearance\n参数：16:9 · 6s · 静音\nPrompt：<同 compiled_prompt>",
  "output_filename": "shot_p1.mp4",
  "output_dir": "renders/s1",
  "handoff_group": "s1",
  "notes": "完成后送入 SceneBuilder，下一镜硬切"
}
```

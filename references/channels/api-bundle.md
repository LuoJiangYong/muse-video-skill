# 交付载体：API / CLI 工程包（`api_bundle`）

> **定位**：面向具备官方 API / CLI / SDK 的视频生成模型（Seedance 2.0/2.5、Sand.ai MAGI-2、可灵 Kling、阿里通义万相 Wan、MiniMax 海螺、Google Veo 3.1 API）。
> **边界**：只产出可一键复制/落盘的命令文本、JSON 载荷、Python SDK 片段或脚本骨架，**绝不代执行网络请求**。

---

## 1. 载体输出规范

每个镜头在 `model_compilation.shots[].execution` 中必须写入：

```jsonc
"execution": {
  "format": "cli | http_json | python_sdk",
  "endpoint": "POST https://api.sand.ai/v2/generations",
  "upload_steps": [
    "ASSET_ID=$(curl -fsS https://api.sand.ai/v1/assets -H \"Authorization: Bearer $SAND_API_KEY\" -F \"file=@D:/.../storyboard_p1.png\" | python -c \"import json,sys; print(json.load(sys.stdin)['id'])\")"
  ],
  "command_or_payload": "...",
  "output_filename": "shot_p1.mp4",
  "output_dir": "renders/s1",
  "notes": "异步任务，需轮询 task_id 获取 MP4 URL"
}
```

---

## 2. 本机素材路径与跨平台规则

1. **展示给人复制的本机路径**（HTML 资产区 / 操作说明）：优先保留 Windows 原生可读路径（如 `D:\hermes workspace\...\frames\storyboard_p1.png`），方便用户在资源管理器或文件框直接粘贴。
2. **嵌入 CLI / `curl` / SDK 的文件路径**：
   - `arkcli`（火山方舟）：**禁止 `@本地路径`**（Windows bug），视频侧用 Files API `file_id` 或公网 URL；
   - `curl -F "file=@..."`（如 Sand.ai `/v1/assets`）：统一使用**正斜杠** `D:/.../file.png` 并加双引号，避免空格与反斜杠转义失败；
   - 仅接受公网 URL 的 API（DashScope Wan / MiniMax / Kling）：`upload_steps` 明确提示先上传至 OSS / 对象存储或图床，并将 URL 回填 `file_registry[].remote_refs.public_url`。

---

## 3. 导出产物形态

运行 `scripts/export_html.py --compilation` 与 `scripts/export_handoff.py --format api` 时同步产出：
1. **交互式 HTML 编译控制台**：每镜带「📋 复制上传命令」「📋 复制生成指令」「📋 复制 Prompt」「📋 复制本机素材路径」按钮，并高亮显示 `PENDING` / 缺 URL 资产。
2. **按镜或整批脚本骨架（可选落盘）**：如 `exports/api-bundle-<provider>.md` 或逐镜 JSON 载荷文件，方便用户审计后自行执行。

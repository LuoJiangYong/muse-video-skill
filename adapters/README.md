# Muse Video — Optional Execution Adapters（可选外置执行器）

> **边界声明**：本目录为**完全可选、由用户显式手动运行的命令行执行层**，与 Muse Video Skill 本体解耦。AI Agent 在策划与 Phase 7.5 编译期间**绝不会自动调用本目录产生网络请求或扣费**。
> 默认模式始终为 **`--dry-run`**（0 费用、0 外网请求）；仅当用户明确传入 `--execute` 时才会提交任务。

---

## 快速使用

```bash
# 1. 查看已注册执行适配器
python adapters/runner.py --list-providers

# 2. 干跑预检（默认行为：校验映射模型、本机参考图路径、输出路径与请求体）
python adapters/runner.py --input projects/<your-project>/project-state.json --provider custom-openai --dry-run

# 3. 显式单镜试跑（先跑 S01 确认效果与计费）
export MUSE_BASE_URL="https://your-gateway.example.com/v1"
export MUSE_API_KEY="your-api-key"
python adapters/runner.py --input projects/<your-project>/project-state.json --provider custom-openai --shots S01 --execute

# 4. 断点续传（读取 renders/render-manifest.json，已有 task_id 仅继续轮询，绝不重复扣费）
python adapters/runner.py --input projects/<your-project>/project-state.json --provider custom-openai --resume --execute
```

---

## 核心保障机制

- **默认干跑护栏**：不传 `--execute` 绝不发出任何 HTTP 请求。
- **幂等账本防重复扣费**：每条任务提交成功拿到 `task_id` 后立刻落盘至 `renders/render-manifest.json`；断网/超时后 `--resume` 优先续查原任务。
- **统一落盘契约**：所有适配器严格按 `renders/s<scene_id>/shot_p<panel_id>.mp4` 落盘，下载后校验 MP4 文件头，并自动调用 `ffprobe`（若已安装）记录真实分辨率/码率/时长/音轨。
- **零秘密泄漏**：API Key 仅从环境变量读取，日志与账本自动脱敏。

---

## 为新平台贡献适配器

请阅读 [`docs/ADAPTER_SPEC.md`](../docs/ADAPTER_SPEC.md) 与 [`CONTRIBUTING.md`](../CONTRIBUTING.md)，参考范本 [`adapters/providers/custom_openai.py`](providers/custom_openai.py)，并确保通过合约测试：

```bash
python -m unittest discover -s adapters/tests -v
```

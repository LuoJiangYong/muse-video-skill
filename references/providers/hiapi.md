---
id: "hiapi"
name: "HiAPI"
category: "aggregator"
sponsored: false
verification_status: "pending-qa"
qa_date: ""
console_visible: false
protocols:
  - "rest_async"
auth:
  env_api_key: "MUSE_HIAPI_API_KEY"
  env_base_url: "MUSE_HIAPI_BASE_URL"
  default_base_url: "https://api.hiapi.sh/v1"
  mcp_endpoint: ""
asset_upload_mode: "multipart"
supported_models:
  seedance-2.6/text-to-video: "seedance-2.6/text-to-video"
  seedance-2.6/image-to-video: "seedance-2.6/image-to-video"
  seedance-2.6/reference-to-video: "seedance-2.6/reference-to-video"
  seedance-2.6-flash/text-to-video: "seedance-2.6-flash/text-to-video"
  seedance-2.6-flash/image-to-video: "seedance-2.6-flash/image-to-video"
  seedance-2.6-flash/reference-to-video: "seedance-2.6-flash/reference-to-video"
  kling-4.5-preview/text-to-video: "kling-4.5-preview/text-to-video"
  kling-4.5-preview/image-to-video: "kling-4.5-preview/image-to-video"
  happywan/text-to-video: "happywan/text-to-video"
  happywan/image-to-video: "happywan/image-to-video"
  happywan/reference-to-video: "happywan/reference-to-video"
  happywan-prime/text-to-video: "happywan-prime/text-to-video"
  happywan-prime/image-to-video: "happywan-prime/image-to-video"
  happywan-prime/reference-to-video: "happywan-prime/reference-to-video"
  pixverse-v7/text-to-video: "pixverse-v7/text-to-video"
  pixverse-v7/image-to-video: "pixverse-v7/image-to-video"
  pixverse-v7/reference-to-video: "pixverse-v7/reference-to-video"
  seedream-5.5: "seedream-5.5"
  doubao-seedream-5-5-261028: "seedream-5.5"
allowed_hosts:
  - "api.hiapi.sh"
  - "temp.hiapi.sh"
  - "temp.hiapi.ai"
  - "cdn.hiapi.ai"
docs_url: "https://hiapi.ai/en/docs"
pricing_url: "https://hiapi.ai/en/pricing"
community_perk: ""
summary: "通过 HiAPI 异步任务生成视频或 Seedream 参考图"
---

# HiAPI 执行通道

## 配置与预检

按[迁移说明](https://hiapi.ai/en/blog/migrate-to-api-hiapi-sh)和 [OpenAPI](https://hiapi.ai/openapi.json)，默认网关为 `https://api.hiapi.sh/v1`。仅从环境变量读取 `MUSE_HIAPI_API_KEY`，缺省时读取 `MUSE_API_KEY`。如需指定可信网关，依次使用 `--base-url`、`MUSE_HIAPI_BASE_URL`、`MUSE_BASE_URL`，地址包含 `/v1`。

```bash
python adapters/runner.py --input project-state.json --provider hiapi --shots S01 \
  --model-override seedance-2.6-flash --dry-run --json
```

预检不会上传或提交。检查 `preview.error`、缺失素材和 `preview.payload.model`，再核对[公开计费页](https://hiapi.ai/en/pricing)。确认后将 `--dry-run` 换成 `--execute` 才会发起请求，生成任务可能产生费用。

## 模型与素材

按 `--model-override`（或 `MUSE_MODEL_OVERRIDE`）、镜头 `sub_model`、项目 `model_compilation.target_model` 的顺序选择[模型](https://hiapi.ai/docs/models.json)。请显式选择版本，旧编译器 ID 不自动升级。视频模型可写族名，也可写完整 ID。无素材时追加 `/text-to-video`，有首帧时追加 `/image-to-video`，其余参考素材使用 `/reference-to-video`。指定完整 ID 时必须与素材模式匹配。

| 模型族 | 首尾帧与参考模式 | 音频参数 |
|---|---|---|
| `seedance-2.6` | 首帧、可选尾帧，比例固定为 `adaptive`。参考模式需要视频，可附 30 张图 | `generate_audio` |
| `seedance-2.6-flash` | 首帧、可选尾帧，按实测反馈固定传 `adaptive`。参考模式最多 10 张图 | `generate_audio` |
| `kling-4.5-preview` | 首帧、可选尾帧。仅支持 480p、1080p，无多参考模式 | 无开关 |
| `happywan`、`happywan-prime` | 首帧、可选尾帧，参考模式最多 50 张图 | `audio` |
| `pixverse-v7` | 仅首帧，参考模式最多 30 张图 | 无开关 |
| `seedream-5.5` | 文生图或最多 10 张参考图，兼容 `doubao-seedream-5-5-261028` | 不适用 |

- 首尾帧与普通参考图分开使用。参考图保留输入顺序，不传权重、独立负面提示词和结构化运镜。音视频参考仅接受已有 HTTPS URL。
- 优先使用已有的 HTTPS 素材地址，适配器不下载或重压远程文件。执行时本地 JPEG、PNG、WebP 经 [multipart 上传](https://hiapi.ai/en/docs/api-references/assets/uploads)，返回的公开链接有效期为 24 小时。超过 2 MiB 的图片使用环境中已有的 Pillow 在内存中压成 JPEG，可能缩小尺寸并丢失透明度。缺少编码器或压缩后仍超限时停止，请预先缩小图片。原文件保持不变。
- 视频镜头的 `execution.output_filename` 必须以 `.mp4` 结尾，Seedream 必须以 `.png` 结尾，例如 `shot_p1.png`。预览和提交都会检查扩展名，不匹配时不提交任务。runner 沿用视频下载器，图片的 `mp4_ftyp_ok` 为假属预期。
- [Seedream 5.5](https://hiapi.ai/models/seedream-5.5/llms.txt) 的 `resolution` 可填 `1K`、`1.5K` 或 `2K`。省略时不传 `size`，默认按 2K 计费，每张参考图另行计费。
- 使用[标准版 Seedance 2.6](https://hiapi.ai/models/seedance-2.6-reference-to-video/llms.txt)、[HappyWan](https://hiapi.ai/models/happywan-reference-to-video/llms.txt) 或 [HappyWan Prime](https://hiapi.ai/models/happywan-prime-reference-to-video/llms.txt) 的参考模式时，参考视频总时长也计入费用。
- **已知限制**：据项目作者反馈，HappyWan 和 HappyWan Prime 即使传 `audio: false`，成片仍可能有声音。我们未独立复现。需要静音时请检查音轨并在后期移除。Kling 和 PixVerse 的上述接口也无法保证静音。

## 轮询与恢复

[提交任务](https://hiapi.ai/en/docs/api-references/media-generation/create-task)遇到 429 时由 runner 有限重试，401、403 直接失败。同一进程内同一次提交的自动重试复用 `Idempotency-Key`。拿到 `data.taskId` 后立即[查询状态](https://hiapi.ai/en/docs/api-references/media-generation/get-task)，后续轮询间隔默认从 8 秒开始指数增长，最多 20 秒。轮询遇到瞬时 403、429 等错误会有限重试，默认每次最多重试两次，可用 `--max-retries` 调整。

**重复计费风险**：本地超时、连续查询失败或下载失败后，即使用 `--resume` 也可能再次提交并重复计费。重跑前先凭 `taskId`（账本中的 `task_id`）查询远端状态。长视频建议按时长调大 `--timeout`。按[异步接口总览](https://hiapi.ai/en/docs/api-guides/media-generation)，远端终态为 `fail` 时退回预留款项，本地超时无法确认远端失败。

runner 仅续查账本中状态为 `queued` 或 `running` 的任务。续查按镜头 ID 匹配，跳过提交前校验，也不核对模型和输出路径。请为图片和视频使用不同的镜头 ID 和输出目录，避免旧任务覆盖当前文件。

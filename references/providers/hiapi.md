---
id: "hiapi"
name: "HiAPI"
category: "aggregator"
sponsored: true
verification_status: "verified"
qa_date: "2026-12-25"
console_visible: true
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
  kling-4.0-flash/image-to-video: "kling-4.0-flash/image-to-video"
  kling-4.0-flash/reference-to-video: "kling-4.0-flash/reference-to-video"
  kling-4.0-flash/text-to-video: "kling-4.0-flash/text-to-video"
  kling-4.0/image-to-video: "kling-4.0/image-to-video"
  kling-4.0/text-to-video: "kling-4.0/text-to-video"
  minimax-h3: "minimax-h3"
  minimax-h3-lite/image-to-video: "minimax-h3-lite/image-to-video"
  minimax-h3-lite/reference-to-video: "minimax-h3-lite/reference-to-video"
  minimax-h3-lite/text-to-video: "minimax-h3-lite/text-to-video"
  minimax-h3-max-turbo/image-to-video: "minimax-h3-max-turbo/image-to-video"
  minimax-h3-max-turbo/text-to-video: "minimax-h3-max-turbo/text-to-video"
  minimax-h3-max/image-to-video: "minimax-h3-max/image-to-video"
  minimax-h3-max/reference-to-video: "minimax-h3-max/reference-to-video"
  minimax-h3-max/text-to-video: "minimax-h3-max/text-to-video"
  seedance-2.5-flash/image-to-video: "seedance-2.5-flash/image-to-video"
  seedance-2.5-flash/reference-to-video: "seedance-2.5-flash/reference-to-video"
  seedance-2.5-flash/text-to-video: "seedance-2.5-flash/text-to-video"
  seedance-2.5/image-to-video: "seedance-2.5/image-to-video"
  seedance-2.5/reference-to-video: "seedance-2.5/reference-to-video"
  seedance-2.5/text-to-video: "seedance-2.5/text-to-video"
  veo-3.1-fast/image-to-video: "veo-3.1-fast/image-to-video"
  veo-3.1-fast/text-to-video: "veo-3.1-fast/text-to-video"
  veo-3.1-lite/image-to-video: "veo-3.1-lite/image-to-video"
  veo-3.1-lite/text-to-video: "veo-3.1-lite/text-to-video"
  veo-3.1/image-to-video: "veo-3.1/image-to-video"
  veo-3.1/text-to-video: "veo-3.1/text-to-video"
  wan3.0-video: "wan3.0-video"
  wan3.0-video-prime: "wan3.0-video-prime"
  seedream-5.5: "seedream-5.5"
  doubao-seedream-5-5-261028: "seedream-5.5"
allowed_hosts:
  - "api.hiapi.sh"
  - "uploads.hiapi.sh"
  - "temp.hiapi.sh"
  - "temp.hiapi.ai"
  - "cdn.hiapi.ai"
docs_url: "https://hiapi.ai/en/docs"
pricing_url: "https://hiapi.ai/en/pricing"
community_perk: "通过 Muse Video 专属链接注册送 200 积分，首充额外多送 5%（最高 $5，可与官网当期充值活动叠加）"
summary: "一个 Key 调用 150+ 图像/视频/音频/文本模型，按量付费，失败自动退费"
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

按 `--model-override`（或 `MUSE_MODEL_OVERRIDE`）、镜头 `sub_model`、项目 `model_compilation.target_model` 的顺序选择[模型](https://hiapi.ai/docs/models.json)。请显式选择版本，旧编译器 ID 不自动升级。

`wan3.0-video`、`wan3.0-video-prime` 和 `minimax-h3` 直接使用原 ID，不加模式后缀。其余视频模型可写族名或完整 ID。通常无素材时用 `/text-to-video`，有首帧时用 `/image-to-video`，其余参考素材用 `/reference-to-video`。完整 ID 要与素材模式匹配。仅接入生成任务，不接入编辑、续写或动作控制。

| 模型族 | 首尾帧与参考模式 | 音频参数 |
|---|---|---|
| `seedance-2.6` | 首帧、可选尾帧，比例固定为 `adaptive`。参考模式需要视频，可附 30 张图 | `generate_audio` |
| `seedance-2.6-flash` | 首帧、可选尾帧，按实测反馈固定传 `adaptive`。参考模式最多 10 张图 | `generate_audio` |
| `kling-4.5-preview` | 首帧、可选尾帧。仅支持 480p、1080p，无多参考模式 | 无开关 |
| `happywan`、`happywan-prime` | 首帧、可选尾帧，参考模式最多 50 张图 | `audio` |
| `pixverse-v7` | 仅首帧，参考模式最多 30 张图 | 无开关 |
| `veo-3.1`、`veo-3.1-fast`、`veo-3.1-lite` | 文本或单首帧，4、6、8 秒，720p/1080p，标准版和 Fast 另有 4k。16:9 或 9:16，图生可用 auto | `generate_audio` |
| `wan3.0-video`、`wan3.0-video-prime` | 2–30 秒，480P/720P/1080P。文本、首尾帧或参考图（最多 10 张），音频参考最多 5 条，须配图或视频。仅标准版接受视频参考（最多 5 条） | `audio` |
| `minimax-h3` | 4–15 秒，仅 2K。文本、首尾帧或参考素材（图 5、视频 3、音频 3）。音频不能单独使用 | 无开关 |
| `minimax-h3-lite` | 4–15 秒，480P/768P。文本、首尾帧或参考素材（图 9、视频 3、音频 3）。参考模式至少一图或一段视频 | 无开关 |
| `minimax-h3-max` | 0.92–15 秒，480P/768P/1080P。文本、首帧或尾帧、参考素材（图 9、视频 3、音频 3）。混合帧与参考时用参考模式，传必填的 `prompt_expansion_mode: balanced` | 无开关 |
| `minimax-h3-max-turbo` | 1–15 秒，480P/768P/1080P。文本或首帧，可附尾帧，无参考模式 | 无开关 |
| `kling-4.0`、`kling-4.0-flash` | 标准版 3–30 秒，720p/1080p。Flash 3–20 秒，仅 720p。都接受文本或单首帧，仅 Flash 支持参考图（最多 10 张），图片须为 JPEG 或 PNG | 无开关 |
| `seedance-2.5` | 4–30 秒，文本和首尾帧支持 720p/1080p。图生固定 `adaptive`，可附图和音频。参考模式另有 480p，必须带视频（最多 10 条），可附 30 张图和 10 条音频 | `generate_audio` |
| `seedance-2.5-flash` | 4–30 秒，480p/720p。文本、首尾帧（固定 `adaptive`）或参考素材（图 10、视频 5、音频 5） | `generate_audio` |
| `seedream-5.5` | 文生图或最多 10 张参考图，兼容 `doubao-seedream-5-5-261028` | 不适用 |

- 请在镜头中写明 `duration` 和 `resolution`。runner 缺省使用 5 秒和 1080p，部分模型不接受。适配器按模型转换分辨率大小写，不自动切换档位。H3 Max 和 Max Turbo 可用小数秒，项目 Schema 的镜头时长下限仍为 1 秒。
- 除表中注明的情况，首尾帧和普通参考素材分开使用。参考素材按类型保留输入顺序，不传权重和结构化运镜。音视频参考仅接受已有 HTTPS URL，不会把参考音频当作替换音轨。请自行核对素材格式、尺寸和时长，适配器不下载远端素材做探测。
- 适配器不单独传 `negative_prompt`，也不把它拼入正向提示词。[Veo 3.1 Lite 文生视频文档](https://hiapi.ai/models/veo-3.1-lite-text-to-video/llms.txt)列出了该字段，但实测请求被拒绝。为兼容起见，标准版、Fast 和图生模式也省略该字段。只有 Lite 文生视频实测确认了拒绝行为。
- 优先使用已有的 HTTPS 素材地址，适配器不下载或重压远程文件。执行时本地 JPEG、PNG、WebP 经 [multipart 上传](https://hiapi.ai/en/docs/api-references/assets/uploads)，返回的公开链接有效期为 24 小时。超过 2 MiB 的图片使用环境中已有的 Pillow 在内存中压成 JPEG，可能缩小尺寸并丢失透明度。缺少编码器或压缩后仍超限时停止，请预先缩小图片。原文件保持不变。
- 视频镜头的 `execution.output_filename` 必须以 `.mp4` 结尾，Seedream 必须以 `.png` 结尾，例如 `shot_p1.png`。预览和提交都会检查扩展名，不匹配时不提交任务。runner 沿用视频下载器，图片的 `mp4_ftyp_ok` 为假属预期。
- [Seedream 5.5](https://hiapi.ai/models/seedream-5.5/llms.txt) 的 `resolution` 可填 `1K`、`1.5K` 或 `2K`。省略时不传 `size`，默认按 2K 计费，每张参考图另行计费。
- 使用[标准版 Seedance 2.6](https://hiapi.ai/models/seedance-2.6-reference-to-video/llms.txt)、[HappyWan](https://hiapi.ai/models/happywan-reference-to-video/llms.txt) 或 [HappyWan Prime](https://hiapi.ai/models/happywan-prime-reference-to-video/llms.txt) 的参考模式时，参考视频总时长也计入费用。
- [标准版 Seedance 2.5](https://hiapi.ai/models/seedance-2.5-reference-to-video/llms.txt)、[Wan 3.0 标准版](https://hiapi.ai/models/wan3.0-video/llms.txt)、[H3](https://hiapi.ai/models/minimax-h3/llms.txt) 和 [H3 Lite](https://hiapi.ai/models/minimax-h3-lite-reference-to-video/llms.txt) 同样计入参考视频秒数。[Seedance 2.5 Flash](https://hiapi.ai/models/seedance-2.5-flash-reference-to-video/llms.txt) 参考模式按是否带视频分档。[Veo](https://hiapi.ai/models/veo-3.1-lite-image-to-video/llms.txt) 请按音频开关、分辨率和时长核价。
- Wan 3.0 标准版的公开文档写明每段参考视频为 1–15 秒，实测接口拒绝了 1.2 秒的素材，返回的范围是 2–30 秒。建议每段用 **2–15 秒**，参考视频合计不超过 15 秒，连同输出不超过 30 秒。适配器只按每段至少 2 秒排除必然超限的组合，不读取远程视频时长。请在提交前核对实际时长。
- **已知限制**：据项目作者反馈，HappyWan 和 HappyWan Prime 即使传 `audio: false`，成片仍可能有声音。我们未独立复现。需要静音时请检查音轨并在后期移除。Kling 和 PixVerse 的上述接口也无法保证静音。

## 轮询与恢复

[提交任务](https://hiapi.ai/en/docs/api-references/media-generation/create-task)遇到 429 时由 runner 有限重试，401、403 直接失败。同一进程内同一次提交的自动重试复用 `Idempotency-Key`。拿到 `data.taskId` 后立即[查询状态](https://hiapi.ai/en/docs/api-references/media-generation/get-task)，后续轮询间隔默认从 8 秒开始指数增长，最多 20 秒。轮询遇到瞬时 403、429 等错误会有限重试，默认每次最多重试两次，可用 `--max-retries` 调整。

**超时与断点恢复**：共享 runner 已将本地轮询超时 / 下载失败与远端终态解耦，并会在 `--resume` 前校验 `provider`、`remote_model` 与输出路径。长视频仍建议按时长调大 `--timeout`；重跑前如需人工确认，也可凭账本中的 `task_id` 查询远端状态。按[异步接口总览](https://hiapi.ai/en/docs/api-guides/media-generation)，远端终态为 `fail` 时自动退回预留款项。

请为图片和视频分别使用不同的镜头 ID 与输出目录；若切换模型或输出路径，runner 会在 `--resume` 时中止并报 `RESUME_MISMATCH` 以保护现有文件。

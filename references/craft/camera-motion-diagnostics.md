# AI 视频运镜可行性诊断矩阵 — Camera Motion Diagnostics

> **定位**：把「传统电影摄影机能拍的运镜」翻译成「2026 主流 AI 视频模型真正稳得住的运镜」。DP 在 Phase 4 选运镜、Review Council 摄影席审稿时必查。

---

## 一、红黄绿可行性总表（跨模型通用基准）

| 运镜类型 | 稳定等级 | 适用模型强项 | 常见 AI 崩坏模式 | 商业级安全降级方案 |
|---|:---:|---|---|---|
| **极慢匀速推轨（Slow Dolly-In）** | 🟢 极稳 | 全模型（Seedance / Flow / Kling / Wan / MAGI-2） | 几乎无崩坏，仅注意文字贴标微微缩放 | 首选情绪沉浸与产品凝视运镜 |
| **极慢拉远揭示（Slow Pull-Back）** | 🟢 极稳 | 全模型 | 过度拉远时边缘凭空补出杂乱建筑 | 声明“smooth steady pull-back revealing [明确背景]” |
| **固定三脚架微动（Static Locked-Off）** | 🟢 极稳 | 全模型（Seedance `--camera-fixed`） | 仅画面主体和粒子运动，零空间漂移 | 适合产品微距、中文包装特写、韦斯安德森对称美学 |
| **平面横移跟拍（Lateral Tracking）** | 🟢 极稳 | Flow / Seedance / Kling / MiniMax | 前景遮挡物过多时主体偶发闪烁 | 保持主体在水平中线附近，减少高频竖杆遮挡 |
| **微幅垂直升降（Gentle Crane Up/Down）** | 🟢 极稳 | 全模型 | 幅度过大时地平线透视变形 | 控速柔和，单镜升降幅 ≤30° 仰俯变化 |
| **温和弧线环绕（30°–75° Orbit）** | 🟡 可控 | Kling（`camera_control`）/ Seedance 2.5 / MAGI-2 | 超过 90° 后产品背面或人物侧脸易漂移 | 绕拍角度控在 **30°–60°**；若需看背面，切第二镜用背面三视图首帧接力 |
| **低机位动态追拍（Low-Angle Chase）** | 🟡 可控 | Flow (Omni 1.2 Flash) / Seedance / Kling | 路径存在岔路/断层时载具脱轨或分裂 | 必须先过 `CAP-001` 首帧单轨拓扑预审 + 声明 `single continuous unbroken tracking shot, no cuts` |
| **呼吸感轻手持（Subtle Handheld）** | 🟡 可控 | MAGI-2 / Veo / Seedance | 晃动词过猛会触发画面果冻畸变 | 用 `subtle organic handheld breathing` 替代 `shaky/chaotic handheld` |
| **主观穿梭 / FPV 俯冲（POV Fly-Through）** | 🟡 高技巧 | Kling / Seedance 2.5 / Flow | 穿越狭窄门洞后空间逻辑突变、尾段乱飞 | 穿云/穿水帘等软遮挡（Cloud Wipe）极稳；穿硬门框拆成两镜用遮挡切衔接 |
| **连续 360° 绕拍人脸 / 复杂包装** | 🔴 高危必崩 | 多数模型易丢五官/乱码 | 绕到后脑再转回正面时换了一张脸、文字融化 | **强制降级**：拆为 2 镜——① 45° 温和弧推正面 + ② 切侧/背面独立首帧 |
| **高速甩镜（Whip Pan）+ 连续多房间穿越** | 🔴 高危必崩 | 仅极少数长镜模型偶成 | 运动模糊后生成随机无关空间、人物瞬移 | **强制降级**：拆为两镜，在各自首尾做 0.2s 方向一致的运动模糊由剪辑期缝合 |
| **一镜到底多步精细双手交互** | 🔴 高危必崩 | — | 手指多指融化、瓶盖凭空消失或瞬移 | **强制降级**：遵循 `CAP-007` 首帧预摆起手势或拆分为「中景起手 → 特写操作 → 反应特写」 |
| **高速俯冲同时 360° 桶滚翻转** | 🔴 高危必崩 | — | 上下颠倒导致人物肢体错乱、重力逻辑崩溃 | **强制降级**：保留顺向俯冲加速，去掉 360° 轴向翻滚，用倾斜 10° 荷兰角替代刺激感 |

---

## 二、防「AI 擅自切镜」锁定句式（Anti-Cut Prompt Lock）

在多镜叙事模型或长时长（6–10s）生成中，模型常在第 2–3 秒擅自切到一个莫名其妙的新机位（闪切穿帮）。若设计意图是单镜连贯运镜，必须在编译期追加明确防切镜声明：
- **通用英文锁**：`Single continuous unbroken shot with strictly NO scene cuts or sudden angle jumps.`
- **首帧锁定加强**：`Preserve exact composition, character wardrobe, and typography from the start frame throughout the shot.`

---

## 三、单镜复合运动上限法则

- **4–5 秒镜头**：最多承载 **1 种主运镜**（如“缓慢推轨”）+ **1 种主体核心动作**；
- **6–8 秒镜头**：最多承载 **1 次平滑运镜过渡**（如“缓推 → 减速定格”）+ **1 个主体动作转折**；
- **严禁叠加冲突指令**：切勿同镜写 `static locked tripod` 又写 `fast orbiting FPV drone`。

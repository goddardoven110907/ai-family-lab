# 小AI学问家 · 家庭 AI 成长故事（ai-family-lab）

面向 **10 岁孩子 + 家长 + 长辈** 的 AI 通识互动：跟着团团（粉狐）和蓝蓝（猫头鹰）走过 8 个 AI 发展阶段，看它**能做什么、还做不到什么、风险在哪、怎么和它相处**。

交付单位：**一条不规定时长的家庭探索路线**：8 个探索站，想从哪站开始、想玩几站都行，随时停、随时回来（响应式单页，纯前端离线可跑，保留 4 页 A4 打印卡包与 8 条 H3 动画）。

> **在线试玩**：<https://goddardoven110907.github.io/ai-family-lab/>（v0.8 收口版；历史版本见 [Releases](https://github.com/goddardoven110907/ai-family-lab/releases)）
> 名称暂用工作名「小AI学问家」；候选与建议见 [docs/06-命名提案.md](docs/06-命名提案.md)（正式定名前需做商标/同名复核）
> **下载**：[离线包 v0.8](https://github.com/goddardoven110907/ai-family-lab/releases/download/v0.8/ai-family-lab-v08-offline.zip)（42.2MB，解压双击 index.html 离线玩）· [单文件版 v0.8](https://github.com/goddardoven110907/ai-family-lab/releases/download/v0.8/ai-family-lab-v08-single.html)（54.6MB，内嵌 8 条动画）· 本地成品 `mvp/dist/index.html`（Web 外置版，配 `mvp/dist/v06/web/` 使用）
> **A4 打印卡包**：[family-print-pack-A4.pdf](https://github.com/goddardoven110907/ai-family-lab/releases/download/v0.8/family-print-pack-A4.pdf)（4 页）· **许可**：MIT；不收集个人信息、无账号无后端，进度只存在本机 localStorage。

![首页截图](mvp/screenshots/home-1440.png)

## v0.8 · 网页老师评审与收口（2026-12-30）

- 定位：v0.7 锁版后持有人授权「继续优化 AI 实验室」，重点从题面精修转向**普通家庭的真实体验与教学效果**。主评站 Gemini（4 轮）、复核站千问（独立复核），两站一致收敛「可收口上线」；DeepSeek 账号禁言至 2027-01-05 未纳入。
- v0.8 改动（5 项）：① 内容准确性——Day1「红灯行」why 拆两层（机器照新规则走／安全由人判断）、Day14「99% 是猫」why 补全（概率高＝有用线索＋可能认错，看细节核实）；② 双轨指引——14 天地图顶部加一句说明（成长营是主线、实验关联 8 站；8 站也可单独自由逛）；③ 节奏放宽——成长营解锁放宽为「可提前玩下一天」（漏一天不硬卡）；④ 长辈共读——Day14 家长卡加长辈钩子；⑤ 验证覆盖——冒烟新增 360px 成长营地图真点溢出检查＋localStorage 写失败一次性提示。
- 朗读时长实测（v0.8 补）：14 天语料 9,669 字，Windows SAPI Huihui Desktop 实测总时长 2,512s ≈ **41.9 分钟**（每天约 3.0 分钟）；换算成人≈42 分／儿童 0.95×≈44 分／长辈 0.72×≈58 分；rate-3 抽测三天均≈1.38× 基线，与 0.72× 吻合。详见 docs/09。
- 收敛判定（老师原话存档见 docs/10 §七）：Gemini R3「已收敛，无值得做的改进」、R4「确认收敛，可收口」；千问复核「同意已收敛、可收口上线，无阻塞 P1/P2」。
- v0.8 锁版产物（2026-12-30）：`mvp/dist/index.html`（1,668,907 B，sha256 `3e16e531…2a47b`）、`mvp/dist-single/index.html`（54,621,956 B，sha256 `40f455f4…5d087`）、`mvp/dist/ai-family-lab-v08-offline.zip`（42,209,874 B，26 文件，sha256 `29795338…4407`）；局域网**未动**（保留 v0.7 锁版，B3 关闭）。
- 验证（v0.8 最终，2026-12-30）：`validate_camp.py` OK（days=14, questions=91）；`test_smoke.py` 外置 **446 checks**／单文件 **438 checks**，ERRORS=[]；node --check／git diff --check／audit personal 全 exit 0。详见 `docs/10-v0.7-14天成长营交付记录.md` §七。
- v0.9 第一优先（老师建议，记录在案）：导出/导入进度码（防丢档）。

## v0.7 · 14 天 AI 成长营（2026-12-19）

- 定位：**小朋友 + 长辈两大主力受众，兼顾成人**。首页顶部新增「今天第 N 天」成长营入口；旧 8 站地图、动画、打印卡包、成果卡全部保留（从地图/旧入口进入）。
- 成长营：14 天 × 每天 30 分钟（故事 5′ + 背后逻辑实验 15′ + 用 AI 任务 5′ + 判断卡 5′）；共 91 题（含 hint/why）；1/3/7 天间隔复习、错题池进 Day13、Day14 结营挑战 10 题 + 自评 + 结业证书。
- 独立模式：一屏一步、自动朗读 + 静音开关、读题/读选项/听提示、选完立刻 why、刷新续玩、每日盖章解锁下一天、家长卡独立 dialog 隔离。
- 三类受众：小朋友（默认，大按钮自动朗读）/ 长辈（大字慢读，正文 24px、选项 23px、语速 0.72×）/ 成人（紧凑排版 + 完整解析 + 家长卡）。
- v0.7 锁版产物（2026-12-30）：`mvp/dist/index.html`（1,668,108 B，sha256 `2592561f…ae3d2`）、`mvp/dist-single/index.html`（54,621,157 B，sha256 `896a2895…de298`）、`mvp/dist/ai-family-lab-v07-offline.zip`（42,209,475 B，26 文件，sha256 `e0176e43…366ee`）；局域网 `D:/SH-Phonics/dist/ai-family-lab/index.html` 已同步（与 dist 一致）。
- 老师评审与锁版（2026-12-29/30，ChatGPT 6 轮＋Gemini 1 场网页老师评审）：主评 ChatGPT——R1 故事准确性、R2 53 题精修、R3 五维全量复核 A类6＋B类8 全落地、R4 回归干净、R5「没有值得再优化的空间」、R6 最终回归「正式锁版，停止优化，不再修改」；复核站 Gemini 1 场（必须改 0、建议 4→采纳 3 处措辞轻改、1 条按设计意图拒绝）。91 题＝锁版内容版本。
- 验证（锁版最终，2026-12-30）：`mvp/validate_camp.py` OK（days=14, questions=91）；`mvp/test_smoke.py` → **SMOKE OK 424 checks，ERRORS=[]**。详见 `docs/10-v0.7-14天成长营交付记录.md`。

## 当前状态（v0.6.1 基线记录，2026-12-18；v0.7 锁版见上方——8 站探索线全部保留）

- **v0.6.1 已构建**：`mvp/dist/index.html` 1,570,289 字节（Web 外置版，配 `mvp/dist/v06/web/` 使用）；`mvp/dist/v06/web/` 8 条 720p 动画合计 37.87MB（39,714,751 字节）（≤45MB 硬限额）；`mvp/dist-single/index.html` 54,523,338 字节（`--video-mode single`，8 条 base64 内嵌，≤60MB 上限，HTML ≤90MB，仅备选）；离线包 `ai-family-lab-v061-offline.zip` 42,180,256 字节，含 index.html + A4 PDF + `v06/web/` 全部视频/海报/VTT，解压后双击 index.html 即离线运行。
- **v0.6.1 两处更新**：第 8 站答对后显示「下一集：第 N 集 →」按钮（末集不显示，点击后滚回小剧场并聚焦该集页签）；局域网 HTTPS 首次打开时首页底部出现可折叠「局域网证书」安装引导（仅 `https://` 且本机/局域网主机名下显示，GitHub Pages 公网版与 `file://` 不显示，证书文件位于服务根 `/lan-cert.crt`）；`build.py --video-mode single` 现在写入 `mvp/dist-single/index.html`。
- **不回退**：粉 #FF8FBF / 紫 #B99CFF / 天蓝 #7FD3FF；8 阶段任意顺序、不规定时长、无 60 分钟与计时器；不给完成时长；家庭问题钩子保留并进成果卡；四入口（全家/孩子/成人/长辈）；长辈 19px / 朗读 0.8；无中文语音或不支持朗读显示可见兜底；360/390/1440 无横向溢出；console 0 错、无外部请求、离线可跑。
- **8 个 AI 发展阶段（首页地图 + 每站首屏一个主互动）**：
  0. **规则时代**（1950s–1980s）：图灵之问、1955 提案、人写规则、规则写不完、两次寒冬 → 主互动 **时间线 6 卡排序**；首页保留家庭问题小输入与随机问题。
  1. **机器学习**（1980s–2010s）：不写规则、喂例子找规律 → 主互动 **分类器 5 组预设**（如只喂红苹果，遇番茄反而自信认错）。
  2. **深度学习**（2012 前后）：新互动 **deepLearn 层层看特征 3 轮**（低层边色 → 中层局部 → 高层整体），并看会看错/被捷径骗。
  3. **大语言模型**（2017–2022）：**猜下一个词**（概率条+滑杆）+ **捉幻觉 6 关**（核实三问、事实卡），同屏分步切换。
  4. **生成式 AI**（2022 至今）：**魔法口令 4 句**（一次展开 1 张）+ 进阶 4 句型卡（折叠）+ 复制/朗读 + 写句子；讲清每次不一样、细节会错、训练材料偏见。
  5. **多模态**（2023 至今）：新互动 **multimodal 3 轮**（看图+听声+读字三条线索 3 选 1，含隐私与听错/看错）。
  6. **推理与智能体**（2024 至今）：**任务卡 3 张**（预置 AI 回答 → 核实三问 → 采用/先核实/不采用）+ **家庭小项目 9 点子**四字段。
  7. **未来与边界**：**判断小剧场 5 集**（每集 3 选 1，答 3 集盖章，5 集全对解锁第 13 枚徽章）+ **5 条家庭约定** + 回看家庭问题。
- **减字与高级视觉**：首页 = hero 主视觉（H3 魔法书屋插画）+ 大标题「小AI学问家」+ 一句价值 + 一个 CTA + 8 阶段地图；灵感签/每日小侦探/发现册收进「探索口袋」渐进披露。每站首屏 = 阶段号/标题/一句说明/能·还不能/一个主互动；长说明进「展开看说明」。成果卡改毕业证式，未解锁/未填分区默认折叠，已填自动展开（空成果卡首屏约 2987→1855px），打印仍展开 4 页。
- **8 条预置 H3 动画**（每条 7 镜 × 3.75s ≈ 26.37s；1080p/30 母版存 `mvp/v06/anim/out/<id>-1080p.mp4`（本地渲染目录 `D:/AI/tela/out/v06-final/` 同步）；Web 720p/30 CRF28 外置）：
  - id：`rules` `learn` `deep` `llm` `genai` `multimodal` `agent` `future`；中文旁白 56 条精简句（每句 ≤16 汉字，VoiceStudio/OmniVoice 声线 D 童声克隆 speed=2.3，1.86–3.53s）、烧录字幕、原创轻音乐、音效；首帧海报、VTT/SRT 与文字稿。
  - 点击才加载/播放（preload=none）、可跳过、标「预置演示动画」；不自动出声、不强制看完。
  - 条目大小：rules 4.69MB · learn 4.78MB · deep 4.90MB · llm 5.00MB · genai 4.47MB · multimodal 4.47MB · agent 4.85MB · future 4.72MB
- **成长线**：8 枚站印章（规则启程/机器学习/深度学习/大语言模型/生成式AI/多模态/智能体/未来约定）+ 发现册 13 枚徽章（含 5 集全对小剧场通关）+ 集满 8 站解锁毕业卡；空步骤不记完成、不盖章，各站提示不同；旧 v0.5.x localStorage 自动迁移到新 8 站。
- **打印 4 页 A4 卡包**：1 时间线 6 卡 / 2 句型 8 张 / 3 核实三问+错误类型+5 约定+签名 / 4 带领者 8 站脚本+答案。
- **验证**：`build.py`（external/single）+ `node --check` 三 JS + `test_smoke.py` → external **SMOKE OK 316 checks** / single **SMOKE OK 308 checks**，均为 ERRORS=[] / PDF pages 4；离线包 26 文件 `testzip` 通过并与 dist 逐文件一致；局域网修复验证 PASS 46 / FAIL 0（证书引导仅 LAN 显示、`/lan-cert.crt` 可下载、5 集「下一集」链路、390/360 无溢出、0 console/pageerror）；v0.6 基线独立审计（真点击 8 站/13 徽章/8 条视频/打印/空态/迁移/多宽度/无语音兜底/外链与控制台）PASS=336 FAIL=0 仍适用；截图刷新至 `mvp/screenshots/`（41 张：1440 桌面 14 张 + 768/390/360 各 9 张）；dist sha256 `3c48a8b3eb70360b39079d3cba215f67624390879511be82bb27041d5beb2331`、单文件 sha256 `433f7dbcb62b537c61a60984a63a032413b3fae225684eeacbdc9449f1159ecc`、离线包 sha256 `2670873a6ff9a32d8cedeed266f08fb3d4e267bef71fed8027ecd3517126453a`、PDF sha256 `c12671cd8395fbaf17fdd89ebf0ea47ce2477b6298d1240dfeb981c094ac7f7f`。

## 目录

```
ai-family-lab/
  README.md
  direction-approved.md        设计方向与 v0.2–v0.6 验收记录（含 v0.6 节）
  docs/
    01-60分钟流程.md            v0.6 八阶段探索站流程（文件名沿用旧名，含各版变更）
    02-预置数据.json            全部预置数据（8 阶段、deepLearn、multimodal、时间线/分类器/猜词/幻觉/句型/魔法口令/任务卡/小剧场/约定/问题池/徽章/印章）
    03-动画美术与提示词手册.md    v0.6 八集风格圣经、56 条完整 H3 提示词、旁白/字幕、验收与双轨规范
    04-样片v06交付记录.md       样片 v2 与 8 集最终交付/实测记录
    05-v06最终交付清单.md        v0.6 最终交付清单（母版/Web/窗口/测试/截图/命名候选）
    06-命名提案.md               软件命名提案（小特候选与风险 + 小π页面备选 + 建议）
    07-v0.6.1更新记录.md          v0.6.1 两处更新、产物 SHA-256 与验证记录
  mvp/
    build.py                    默认 external：dist/index.html + dist/v06/web/*；--video-mode single 内嵌 ≤60MB；硬校验 8 视频/数据
    src/style.css               基础糖果色视觉与旧组件
    src/style_v06.css           v0.6 高级视觉：渐变/柔光/毛玻璃/大标题/8 阶段地图/新互动/成果卡/响应式/长辈/打印
    src/body.html               HTML 外壳（朗读栏、兜底提示、favicon）
    src/app-core.js             状态/迁移/8 阶段首页与站点壳/视频懒加载/成果卡/打印
    src/app-steps.js            8 站互动渲染（时间线/分类器/deepLearn/猜词与捉幻觉/魔法口令/multimodal/任务卡与小项目/小剧场与约定）
    src/app-bind.js             事件委托/复制/朗读/打印/视频点击加载/空步骤提示/toast 避让/旧数据
    v06/anim/
      episodes.json             8 集 × 7 镜提示词与 56 条精简旁白
      prompts/<id>/s1..s7.txt   56 条 H3 提示词
      audio/final/*.wav         56 条 D 声线配音（旧 Huihui 备份 audio/final_huihui）+ durations.json
      render_batch.py           H3 批量渲染（--eps --cutoff-min；失败即停）
      mk_episode.py             1080p 母版合成（Pillow 叠层 + 新配音 + 音乐/音效 + 字幕 + VTT/SRT/文字稿）
      build_web.py              1080p → 720p/30 CRF28 Web 版 + poster + vtt + meta.json
      run_window.sh             五窗口脚本（写 pause→停 8081→渲→恢复→验 health/model→报告）
      make_qa.py                8 集逐镜联系表 + 8 集 QA 联系表
      out/<id>-1080p.mp4        8 条 1080p 母版（本地渲染目录 D:/AI/tela/out/v06-final/ 同步）
      logs/                     渲染与窗口报告
    v06/episodes/<id>/          各集成品资料（poster/contact/vtt/srt/script/stills）
    v06/qa/                     8 集逐镜联系表（<id>-sN-sheet.jpg）与 QA 联系表（<id>-qa.jpg）
    v06/web/                    Web 版 <id>.mp4/.jpg/.vtt + meta.json（8 条 ≤45MB）
    v06/sample/                 第 4 阶段样片 v2（审片用，含旧 Huihui 历史配音）
    animation/                  旧 v0.5.2 Pillow 动画引擎（历史保留）
    dist/index.html             构建产物（Web 外置版）
    dist/v06/web/               构建复制的 8 条 Web 视频/海报/VTT
    dist/family-print-pack-A4.pdf  4 页 A4 打印卡包
    dist/ai-family-lab-v06-offline.zip  v0.6 离线包（历史保留）
    dist/ai-family-lab-v061-offline.zip v0.6.1 离线包（index.html + A4 PDF + v06/web/*，解压双击 index.html）
    dist-single/index.html      单文件备选（内嵌 8 条 720p 视频，≤60MB）
    test_smoke.py               Playwright 全流程冒烟（external 316 / single 308 checks）
    screenshots/                最新截图 41 张
```

## 改内容 / 重新构建

```bash
cd C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/mvp
D:/Python311/python.exe build.py
node --check src/app-core.js && node --check src/app-steps.js && node --check src/app-bind.js
D:/Python311/python.exe test_smoke.py
```

- 重新渲染动画需要停 8081（写 `D:/Hermes/logs/service_watchdog.pause` + kill serve.server/strata），渲完立即恢复并验 `/health` 与 `/v1/models` loaded；死线每窗口 ≤60 分钟。
- 重新合成一集：`D:/Python311/python.exe v06/anim/mk_episode.py --id <rules|learn|deep|llm|genai|multimodal|agent|future>`（约 42s/集）；再 `build_web.py --id <id> --master D:/AI/tela/out/v06-final/<id>-1080p.mp4 --poster v06/episodes/<id>/<id>-poster.jpg --vtt v06/episodes/<id>/<id>.vtt --crf 28`。
- 单文件备选：`D:/Python311/python.exe build.py --video-mode single`（输出单 HTML 内嵌 8 条视频，注意 60MB 上限）。
- 测试完整构建前不要清空 `v06/web/`；开发期可用 `LAB_ALLOW_PARTIAL_VIDEOS=1 build.py` 与 `SMOKE_ALLOW_PARTIAL=1 test_smoke.py` 做部分冒烟（仅 interim）。

## 已知限制

- 朗读依赖浏览器 `speechSynthesis` 和系统中文语音包；无中文语音或不支持时显示黄色兜底「请家人读这一页」，不静默失败。
- Web 版视频为 720p/30（1080p 母版在本地），外置相对路径 `v06/web/*.mp4`，需保持目录结构；离线包 zip 解压后双击 index.html。
- 8 条动画均为**预置演示**（H3 渲染 + 预置旁白/画面，非实时生成）；改台词/画面要改 `v06/anim/episodes.json`/提示词并重渲重合成。
- 进度、徽章、当日手选只存本机 localStorage，不跨设备；清浏览器数据重置；每日轮换按本机本地日期。
- 第 7 站约定与小剧场同站：集章看小剧场答完 3 集，5 集全对给第 13 枚徽章；勾选约定只保留约定状态（打印/成果卡仍按勾选数显示）。
- 成果卡信息多，手机上单列长页（全部保留、无横向溢出）；打印 A4 卡包固定 4 页，实体打印机边距/裁切需微调。
- VoiceStudio/OmniVoice 与 H3 渲染依赖本机 GPU、8081 服务与暂停脚本；仅本地离线素材制作期使用，成品不需要网络。

## 后续可做

1. 家庭试用反馈后的交互微调（孩子/长辈卡点）。
2. L1 真 AI 演示的可选引导与风险提示完善；L2 不在首版。
3. 内容池按月扩充（灵感签/每日小侦探/新关卡/新小剧场）；按真实打印机微调 4 页 A4。
4. v0.7 锁版已发布到 GitHub Pages / Releases（2026-12-30）；后续版本按同流程更新在线版、离线包、单文件版与 A4 卡包。

> v0.5.2 及更早历史：成果卡童趣化、移动 toast 避让、旧 6 条 Pillow 动画（12.31MB）等记录保留在 `docs/01-60分钟流程.md` 与 `direction-approved.md`；v0.6 已整体替换为 H3 8 集动画与八阶段页面。

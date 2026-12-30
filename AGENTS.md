# AGENTS.md（ai-family-lab 工程章程）

## 产品边界（北极星 + 明确不做）
- 目标：给 10 岁孩子 + 家长 + 长辈的 AI 通识，离线单文件可跑，一条不规定时长的家庭探索路线 + 14 天成长营。
- 反膨胀门禁：新增关卡/交互必须来自真实试玩反馈（主人或小朋友实测），不做「为了显得丰富」的功能堆叠。
- 明确不做：不做后端/账号/云端同步，不收集个人信息，不依赖网络请求，不做需要安装的客户端。

## 威胁模型（一段话）
- 数据只存在本机 `localStorage`（成长营 key `ai_family_lab_camp_v1`）；无上传、无第三方脚本。
- 面包屑：用户输入只在本地、不拼进 HTML；展示内容一律来自 `docs/02-预置数据.json`（含 camp）。
- 比例原则：没有具体失效模式，不引入加密、校验或依赖。

## 硬红线（逐条可测）
1. 不手改产物：`mvp/dist/index.html`、`mvp/dist-single/`、`mvp/dist/ai-family-lab-v07-offline.zip` 一律由 `mvp/build.py` / `mvp/release_v07.py` 生成。
2. 数据源单一：内容改动先进 `docs/camp-v07.json` 或 `docs/02-预置数据.json`，再 `apply_camp_data.py` 合并；改完必跑 `validate_camp.py`。
3. 构建 + 冒烟全绿才算完成：`build.py` → `test_smoke.py`；失败不交付、不许删断言凑过。
4. 测试不碰联网、不依赖外部服务；渲染检查用本地 Playwright 临时上下文。
5. 体积硬上限：外部版 `dist/index.html` ≤45MB、单文件版 ≤60MB（`build.py` 内写明）；不得为过上限删动画或降质。
6. 题量/题号一改就必须同步 `validate_camp.py` 与对应文档（成长营 91 题）；不悄悄改题量。
7. 部署/同步到 `D:/SH-Phonics/dist/ai-family-lab/` 属发布动作，需明确授权，且先备份。`release_v07.py` 默认不碰 LAN，只有 `--sync-lan`＋非空 `--lan-authorized` 同时给出才同步（原子写、每次时间戳备份、失败不改目标）。

## 文档职责
| 文件 | 主责 |
| --- | --- |
| README.md | 上手、版本要点、产物路径与校验值 |
| AGENTS.md | 本章程（边界/红线/交付命令），不写易变细节 |
| docs/02-预置数据.json | 打卡内容 source of truth（camp 合并后） |
| docs/09-14天成长营大纲.md | 成长营设计与题目口径 |
| docs/10-v0.7-14天成长营交付记录.md | 交付证据与产物清单 |

## 交付前（固定顺序）
```sh
D:/Python311/python.exe mvp/validate_camp.py
D:/Python311/python.exe mvp/build.py
D:/Python311/python.exe mvp/test_smoke.py
git diff --check
```
- 报告检查数（`SMOKE OK N checks`）、跳过项、未验证平台（iOS 真机 / 老 iPad 实测另记）。

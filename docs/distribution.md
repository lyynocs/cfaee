# 发布与分发方案

目标：**引用锚点放在论文/DOI 和 Hugging Face，GitHub 做项目主页，ModelScope 只做中文镜像。**
平台会变，Git 仓库 + DOI 才是资产。

## 1. 各平台放什么

| 平台 | 放什么 | 不放什么 | 作用 |
|---|---|---|---|
| GitHub | 代码、schema、规范、文档、标注 JSONL（不含正文） | 公告全文、大文件 | 项目主页、issue、CI |
| Hugging Face（公开） | 标注、schema、数据集卡、评测脚本说明 | 正文（公开仓库） | 国际研究者入口、`load_dataset` |
| Hugging Face（gated） | 标注 + 正文 + manifest | — | 正文唯一官方出口，需同意条款 |
| Zenodo | 发布快照（GitHub release 触发） | — | DOI、长期存档 |
| ModelScope | 标注 + 文档（镜像） | **正文不要放** | 国内访问与中文社区曝光 |
| Papers with Code | 数据集条目、baseline 数字 | — | 国际索引 |

## 2. GitHub

1. 建组织（如 `cfaee-project`），仓库名 `cfaee`，README 首屏写清"是什么/为什么/怎么用/怎么引"。
2. 保护 `main`：schema 与数据变更走 PR，CI 跑 `validate.py`。
3. Release：`v0.1.0` 起每个版本打 tag，release notes 写清数据量与变更。
4. 话题标签：`chinese-nlp`、`financial-nlp`、`event-extraction`、`dataset`、`benchmark`。

## 3. Hugging Face

公开数据集仓库：

- 上传 `data/*.jsonl`、`schema/`、`dataset_card.md`（改名为 `README.md`）；
- 配置 `load_dataset` 的 JSON 加载器；
- 数据集卡里写清 citation、许可、正文不在公开仓库。

门控正文：

1. 新建独立数据集仓库（如 `cfaee-text`），在 Settings → Gated 打开；
2. 门控表单要求：姓名、机构、邮箱、用途（研究/商业）、同意"不再分发、遵守来源条款"；
3. 上传 `text/<announcement_id>.txt` 与 `manifest.tsv`；
4. 在公开数据集卡里链接门控仓库，并说明"申请后 1–3 个工作日人工审批"；
5. 定期抽查下载者是否违规再分发（发现即关闭访问并记录）。

## 4. Zenodo DOI

- 在 Zenodo 里绑定 GitHub 仓库，开启 release 自动归档；
- 每次 release 生成新 DOI（概念 DOI + 版本 DOI）；
- 把 DOI 写进 README、`CITATION.cff`、HF 数据集卡、论文（如果有）。

## 5. ModelScope

- 只镜像**标注 + 文档 + schema**，不放正文（平台没有等价的门控机制，合规风险高）；
- 在 README 里注明"正文请通过 Hugging Face 门控获取"；
- 同步节奏：每个 GitHub release 后手动同步一次，不要做实时同步（避免两套数据漂移）。

## 6. 许可一致性

三个地方必须一致：仓库 `LICENSE`、HF 数据集卡 `license` 字段、README 说明。

- 标注/元数据：CC BY 4.0；
- 代码：Apache-2.0；
- 正文：不适用（版权归原公司），门控条款单独写。

## 7. 发布后的曝光（被引用的实际路径）

1. 在 Hugging Face 打 tag，进入 `datasets` 搜索；
2. 提交 Papers with Code（数据集条目 + baseline 数字）；
3. 写一篇技术博客/知乎长文：为什么做、和 CCKS 的区别、第一版数字、怎么用；
4. 在 2–3 个中文 NLP/金融科技社群发一次，收集第一批使用者；
5. 每年更新滚动测试集时发一次 release 说明（这是持续被引用的关键）；
6. 如果你的 baseline 被别人的论文当对照，主动提供评测脚本和数字，降低他们复现成本。

## 8. 不要做的事

- 不要为了"看起来大"而堆未标注语料；
- 不要在 ModelScope 或任何平台传公告全文；
- 不要在没有核实许可的情况下把比赛数据二次分发；
- 不要用"刷榜"作为唯一卖点：金融公告的任务定义会随监管规则变化，榜单要能解释。

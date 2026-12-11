# CFAEE 30 篇试标报告

日期：2026-12-11 ｜ 项目：Label Studio `CFAEE 30 篇试标`（project id=3）

## 1. 结论

**试标完成。** 30 篇全部提交，转换后的标注通过 `scripts/validate.py` 校验（0 错误）。

| 项 | 数值 |
|---|---|
| 任务数 | 30 |
| 已标注 | 30（100%） |
| 事件总数 | 31（1 篇 2 个事件，其余各 1 个） |
| 关系数 | **0** |
| 覆盖类型 | 18 类（`other` 2 篇，6.7%） |
| 划分 | train 21 / dev 9 |
| 校验 | **OK**，30 条记录、31 事件、0 关系 |

## 2. 耗时

| 指标 | 值 |
|---|---|
| 平均 | 5.85 分钟 |
| 中位数 | **4.86 分钟** |
| 最短 | 1.84 分钟 |
| 最长 | 18.29 分钟 |
| 合计 | 175.6 分钟（约 2.9 小时） |

**门槛未过**：目标 ≤3 分钟/篇，实际中位 4.86。原因初步判断：README 式 JSON 手写 + 论元较多，而不是文档太长（30 篇里只有 4 篇被截断到 20k）。

## 3. 类型分布（按 doc_type）

| 类型 | 篇数 |
|---|---|
| performance_forecast | 4 |
| major_contract | 3 |
| buyback / equity_incentive / guarantee / equity_transfer / refinancing / regulatory | 各 2 |
| shareholder_change / related_party / dividend / ma / management_change / correction / other / litigation / fund_use_change / restructuring | 各 1 |

（`events_json` 里的实际事件类型分布与 doc_type 基本一致，major_contract 为 4 个事件。）

## 4. 过程问题（供 schema v0.2）

1. **耗时超标**：中位 4.86 分钟 > 3 分钟。建议把门槛改为 **≤5 分钟**，或减少必填论元（尤其 `amount`/`ratio`）。
2. **关系 0 条**：4 篇“进展公告”都没有标 `progress_of`，原因是被指向的原公告不在本批数据里。v0.2 需要三选一：
   - 把原公告一起抽进同一批（推荐）；
   - 允许 `target_announcement_id` 填交易所公告编号/公告 ID（不要求在本数据集内）；
   - 明确“不在数据集就留空”，则关系类样本要单独设计。
3. **`restructuring` 的 amount 必填不合理**：筹划阶段公告常不披露对价，本次只能写 `{"text": "未披露", "normalized": null}` 绕开校验。v0.2 应把 amount 改为可选。
4. **doc_type 导出成中文**：配置里 `alias`/`html` 优先于 `value`，导出的 `doc_type` 是“增持/减持”而不是 `shareholder_change`。转换脚本已做中文→英文映射；长期建议二选一：
   - value 直接用中文，导出统一映射；
   - 去掉 alias/html，保持英文 value。
5. **手写 JSON 出错率高**：首轮 5/30（约 17%）有格式或必填错误（数字后带“元”、空 text、把事件贴进 relations）。建议：
   - 提交前在本地跑一次 `validate`；
   - 或把 `events_json` 换成结构化控件（类型下拉 + 论元表格）。
6. **无双标**：30 条都是单标注，kappa 无法计算。若要做一致性，需补 10 篇隔日重标。
7. **other 占比 6.7%**：可接受，但需检查这 2 篇是否类型表缺项。

## 5. 产物

| 文件 | 说明 |
|---|---|
| `project3_annotations.json` | Label Studio 原始导出（30 任务） |
| `annotations_v0.1.jsonl` | 转成 schema v0.1 的标注，已通过校验 |
| `issues.tsv` | 转换过程中的问题（仅 1 条 trailing comma 自动修复） |
| `annotation_stats.json` | 统计原始数据 |
| `trial_report.md` | 本报告 |

## 6. 未做 / 待确认

- 未提交、未推送任何文件到 GitHub；
- 未补双标，kappa 缺失；
- v0.2 的 schema 修改（amount 可选、关系目标规则、doc_type 编码）尚未落盘。

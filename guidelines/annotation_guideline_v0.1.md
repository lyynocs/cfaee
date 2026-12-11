# CFAEE 标注规范 v0.1

> 状态：草案。用于 200 篇 pilot；pilot 结束后冻结为 v1.0。
> 适用范围：沪深北交易所上市公司公告（不含港股、美股、新三板基础层）。
> 配套文件：`schema/event_schema.json`（记录结构）、`schema/event_types.json`（类型与必填论元）。

## 1. 一条记录是什么

一条记录 = **一篇公告**（不是一家公司、不是一个事项）。同一事项如果发了多篇公告
（首次披露、进展、更正、终止），每篇都是独立记录，用 `relations` 连接。

必填字段：`id`、`source`（交易所、公告 ID、标题、日期、股票代码、URL）、`text.hash`、
`events`、`meta`。

## 2. 事件类型

| 类型 | 定义 | 触发词示例 | 必填论元 |
|---|---|---|---|
| `performance_forecast` | 业绩预告 | 业绩预告、预增、预减、扭亏 | subject, report_period, direction |
| `performance_express` | 业绩快报 | 业绩快报 | subject, report_period |
| `periodic_report` | 定期报告披露 | 年度报告、半年度报告、季度报告 | subject, report_period |
| `major_contract` | 重大合同/中标 | 签订合同、中标、框架协议 | subject, counterparty, amount |
| `investment` | 对外投资、增资 | 对外投资、增资、设立子公司 | subject, amount |
| `ma` | 收购兼并 | 收购、股权收购 | subject, counterparty, amount |
| `restructuring` | 重大资产重组 | 重大资产重组、发行股份购买资产 | subject |
| `equity_transfer` | 股权转让 | 股权转让、协议转让 | subject, counterparty, ratio |
| `shareholder_change` | 增持/减持 | 增持、减持 | subject, direction, shares |
| `buyback` | 股份回购 | 回购、回购方案 | subject, amount |
| `equity_incentive` | 股权激励 | 股权激励、限制性股票 | subject, shares |
| `dividend` | 分红派息 | 利润分配、分红、派息 | subject |
| `refinancing` | 再融资 | 非公开发行、可转债、配股 | subject, amount |
| `guarantee` | 对外担保 | 担保、保证 | subject, counterparty, amount |
| `litigation` | 诉讼/仲裁 | 诉讼、仲裁、起诉 | subject, counterparty |
| `regulatory` | 监管处罚/问询 | 问询函、关注函、行政处罚、立案 | subject |
| `management_change` | 人事变动 | 辞职、聘任、选举 | subject, person, position |
| `trading_halt` | 停牌/复牌 | 停牌、复牌 | subject |
| `delisting_risk` | 退市风险警示 | 退市风险警示、终止上市 | subject, reason |
| `clarification` | 澄清公告 | 澄清、说明 | subject, content |
| `correction` | 更正公告 | 更正、修正 | subject, content |
| `related_party` | 关联交易 | 关联交易 | subject, counterparty, amount |
| `fund_use_change` | 募集资金用途变更 | 变更募集资金用途 | subject, amount |
| `commitment` | 承诺事项 | 承诺、不可撤销承诺 | subject, content |
| `other` | 其他 | — | subject |

规则：

- 一篇公告有多个独立事件时，给多个 `event_id`（e1、e2…），不要合并。
- 一篇公告既更正旧事项、又披露新事项：只标本公告实际陈述的事件；更正用
  `correction` + `corrects` 关系，不重复标被更正的旧事件。
- 纯程序性公告（股东大会通知、董事会决议的程序性表述）标 `other`，并在 `meta.notes` 写明原因。
- 拿不准时选更具体的类型；只有确实无法归类才用 `other`。

## 3. 论元与归一化

| 论元 | 规则 |
|---|---|
| `subject` | 事件主体。上市公司统一归一化为 6 位股票代码；子公司用全称，`normalized: null` |
| `counterparty` | 交易对手、被担保方、诉讼对方、监管机构；上市公司同样用代码，否则 null |
| `amount` | 人民币元。`亿元`×1e8，`万元`×1e4，`元`不变。区间取**下限**；`不超过 X` 取 **X**（上限）。`text` 保留原文 |
| `ratio` | 0–1 小数。`2%` → `0.02`；`10派3元` 这类口径不清的不标 ratio |
| `shares` | 股数，`1,000 万股` → `10000000` |
| `price` | 元/股 |
| `report_period` | `2026`、`2026H1`、`2026Q1`…`2026Q4`；`2025 年度` → `2025` |
| `direction` | 业绩预告：预增/预减/扭亏/首亏/续盈/续亏/略增/略减/不确定；增减持：增持/减持/不变 |
| `currency` | ISO 4217：CNY/HKD/USD/EUR；中文"人民币"→`CNY` |
| `reason` / `purpose` / `content` / `term` | 原样摘要，`normalized: null` |

其他规则：

- 只要文中出现金额就标 `amount`，没有金额的必填项用 `null` 会校验失败 —— 这类类型不应出现在该公告里，
  说明类型选错了，应改用不要求金额的类型。
- `text` 必须是原文的连续片段（用于人工复核）；不要改写、不要补全。
- 金额同时出现"预计"和"实际"时，只标公告的主口径。

## 4. 关系

| 关系 | 含义 | 标注方式 |
|---|---|---|
| `corrects` | 更正此前公告 | `from_event` 是本公告的 correction 事件；`target_announcement_id` 填被更正公告 ID |
| `supplements` | 补充此前公告 | 同上，`target_announcement_id` |
| `replies_to` | 回复问询/监管函 | `from_event` 是回复事件；`target_announcement_id` 填问询公告 ID |
| `progress_of` | 既有事项进展 | 优先 `to_event`（同一记录内），跨公告用 `target_announcement_id` |
| `terminates` | 终止既有事项 | 优先 `to_event`，跨公告用 `target_announcement_id` |
| `supersedes` | 新公告替代旧公告（非更正） | `target_announcement_id` |

关系只标**明确写在公告里的**，不要根据常识推断"应该有关联"。

## 5. 流程与一致性

1. LLM/规则预标注（只作初稿，不作金标）。
2. 人工逐条修正；每篇不超过 3 分钟为目标（预标注后）。
3. 双标 10%–20%（pilot 阶段 40 篇）：两人独立标，算 Cohen's kappa。
   - 事件类型 kappa ≥ 0.70 可用；论元 F1 ≥ 0.80 可用。
   - 低于门槛：先改本规范，再重标，不要直接扩大规模。
4. 分歧仲裁：由第三人（或间隔两周后的自己）裁决，裁决结论写回本规范"边界案例"。
5. 每批标注完成后跑 `python scripts/validate.py`，零错误才入库。

## 6. 边界案例（随标注补充）

- **业绩预告修正**：标 `correction` + `corrects`，被修正的原预告不重复标。
- **停牌 + 重组**：如果公告同时披露停牌和重组方案，标两个事件；只有停牌信息则标 `trading_halt`。
- **减持计划 vs 减持结果**：都属于 `shareholder_change`；计划中的"拟减持"也标，`text` 写"拟减持"。
- **回购方案 vs 回购进展**：进展公告标 `buyback` + `progress_of`。
- **担保额度预计**：标 `guarantee`；额度是"预计不超过"时 amount 取该额度。
- **澄清公告**：公司否认媒体报道但未涉及新事项 → `clarification`，不标 `other`。
- **同一公告中英文版**：视为同一公告，不重复记录。

## 7. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| 0.1 | 2026-12-10 | 初稿：25 类事件、16 个论元角色、6 种关系、归一化规则 |
| 0.2 | 2026-12-11 | `restructuring` 的 amount 改为可选（筹划阶段常未披露）；关系目标允许填交易所公告 ID / 公告编号（不要求在本数据集内）；补充 doc_type 的导出映射说明 |

## 8. v0.2 变更说明（2026-12-11）

1. **`restructuring` 不再强制 amount**：重大资产重组在筹划阶段经常只披露方案、不披露对价。
   没有金额时省略 `amount`，在 `notes` 写“对价未披露”。
2. **关系目标允许外部 ID**：`target_announcement_id` 可以填本数据集的 `交易所-公告ID`，
   也可以填交易所公告 ID 或公告编号（如 `2025-003`），此时不要求被指向公告在本数据集内；
   如果连编号都没有，才留空。
3. **`doc_type` 是 UI 字段**：Label Studio 用 alias/html 显示中文时，导出值可能是中文
   （如“增持/减持”），入库前按 `schema/event_types.json` 的 `zh → 英文 ID` 映射；
   `events_json` 里的 `type` 始终写英文 ID。


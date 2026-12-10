# data/

## 目录内容

| 文件 | 说明 |
|---|---|
| `dev.sample.jsonl` | 5 条**合成**记录，演示格式 |
| `test.sample.jsonl` | 3 条**合成**记录，演示 test split |
| `dev.pred.example.jsonl` | 故意不完美的预测，用于演示评测脚本 |
| `text_manifest.example.tsv` | 正文 manifest 示例，配合 `scripts/fetch_text.py` |
| `texts.example/` | 合成正文，仅用于演示哈希校验 |

## 重要说明

- 以上都是**合成数据**（虚构公司、虚构公告），不是真实公告，不能用于任何评测结论。
- 真实公告正文**不会**出现在本仓库。正文通过 gated Hugging Face 数据集提供；
  或者由使用者按交易所条款自行获取，再用 manifest 校验。
- 每个记录的 `text.hash` 是标注时所用正文的 SHA-256。正文版本不一致（例如后来发了更正）
  会导致哈希不匹配，`fetch_text.py` 会拒绝落盘。

## 正式数据的目录约定（v0.1 起）

```
data/
├── v0.1/
│   ├── train.jsonl
│   ├── dev.jsonl
│   └── test.jsonl
└── manifest.tsv        # 不随仓库分发正文，只分发 manifest 与哈希
```

版本目录随 release 冻结，不原地修改；修订走新版本 + `CHANGELOG.md`。

## data/pilot/（pilot 阶段）

| 文件 | 说明 |
|---|---|
| `candidates.tsv` | 从本机公告库分层抽样的 200 条候选（元数据 + PDF 链接，无正文） |
| `sampling_report.md` | 抽样统计：各类配额、交易所、月份分布 |
| `manifest.tsv` | 正文路径 + SHA-256（正文本身 gitignore） |
| `failures.tsv` | 正文获取失败的条目及原因 |
| `texts/`、`pdf/` | **不提交**，见 `.gitignore` |

pilot 的正文只用于标注，不进入公开仓库；发布时按 gated 流程处理。

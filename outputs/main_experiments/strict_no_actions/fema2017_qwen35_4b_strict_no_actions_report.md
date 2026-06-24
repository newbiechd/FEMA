# FEMA 2017 Qwen3.5-4B Strict No-Actions Run

生成日期：2026-06-23  
模型：`Qwen3.5-4B`  
权重来源：ModelScope  
regime：`main`  
batch size：64  
数据口径：`strict_no_actions`

## 1. 运行产物

- Predictions: `outputs/main_experiments/strict_no_actions/fema2017_qwen35_4b_strict_no_actions_main_20260623T_batch64.jsonl`
- Metrics: `outputs/main_experiments/strict_no_actions/fema2017_qwen35_4b_strict_no_actions_main_20260623T_batch64_metrics.json`
- Data: `data/processed/fema2017_household_plan_strict_no_actions.jsonl`
- Mapping: `configs/fema2017_household_plan_mapping_strict_no_actions.json`

预测行数：20,092 = 5,023 respondents x 4 disclosure levels.

## 2. 主指标

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Mean Confidence | Prediction Distribution |
|---|---:|---:|---:|---:|---:|---|
| D0 | 5,023 | 0.5353 | 0.3487 | 0.5000 | 0.0000 | NO=5,023 |
| D1 | 5,023 | 0.5343 | 0.3581 | 0.4998 | 0.0009 | NO=4,966, YES=57 |
| D2 | 5,023 | 0.6008 | 0.5474 | 0.5794 | 0.0169 | NO=4,060, YES=963 |
| D3 | 5,023 | 0.5893 | 0.5266 | 0.5664 | 0.0490 | NO=4,162, YES=861 |

## 3. 相对 Qwen3.5-2B Strict 的变化

| Disclosure | Accuracy Δ | Macro-F1 Δ | Balanced Accuracy Δ |
|---|---:|---:|---:|
| D0 | +0.0000 | +0.0000 | +0.0000 |
| D1 | -0.0108 | -0.1370 | -0.0257 |
| D2 | -0.0287 | -0.0742 | -0.0430 |
| D3 | -0.0480 | -0.1086 | -0.0688 |

## 4. 4B 内部披露增量

| 对比 | Accuracy Δ | Macro-F1 Δ | Balanced Accuracy Δ |
|---|---:|---:|---:|
| D1 - D0 | -0.0010 | +0.0094 | -0.0002 |
| D2 - D1 | +0.0665 | +0.1893 | +0.0796 |
| D3 - D2 | -0.0115 | -0.0208 | -0.0130 |
| D3 - D0 | +0.0540 | +0.1779 | +0.0664 |

## 5. 混淆矩阵

| Disclosure | True NO -> Pred NO | True NO -> Pred YES | True YES -> Pred NO | True YES -> Pred YES |
|---|---:|---:|---:|---:|
| D0 | 2,689 | 0 | 2,334 | 0 |
| D1 | 2,658 | 31 | 2,308 | 26 |
| D2 | 2,372 | 317 | 1,688 | 646 |
| D3 | 2,394 | 295 | 1,768 | 566 |

## 6. Scaling 对照

| Disclosure | 0.8B Macro-F1 | 2B Macro-F1 | 4B Macro-F1 | 0.8B Balanced Acc. | 2B Balanced Acc. | 4B Balanced Acc. |
|---|---:|---:|---:|---:|---:|---:|
| D0 | 0.3219 | 0.3487 | 0.3487 | 0.5000 | 0.5000 | 0.5000 |
| D1 | 0.4580 | 0.4951 | 0.3581 | 0.5124 | 0.5255 | 0.4998 |
| D2 | 0.5121 | 0.6216 | 0.5474 | 0.5759 | 0.6224 | 0.5794 |
| D3 | 0.4143 | 0.6352 | 0.5266 | 0.5358 | 0.6352 | 0.5664 |

## 7. 结论

`Qwen3.5-4B` 在 strict no-actions 口径下优于 `Qwen3.5-0.8B`，但弱于 `Qwen3.5-2B`。主要原因不是整体随机失效，而是预测分布明显偏向 `NO`，尤其 D1 几乎全为 `NO`。

关键观察：

1. D2 仍然带来明显收益，说明严格口径下的风险、经验、资源和通信上下文仍有效。
2. D3 相对 D2 下降，说明 4B 在当前 prompt 下没有稳定利用额外 D3 变量。
3. 2B 是目前 strict no-actions 口径下表现最好的 dense scaling 点。
4. 4B 的低 confidence 和强 `NO` 倾向提示需要做解码/提示词/模型行为复查，而不是简单解释为规模越大越差。

建议下一步：优先对 4B 做小规模 prompt ablation 或 rerun check，再决定是否继续下载 9B。

## 8. Batch Size 诊断

对前 32 个 respondents 做了 `batch=1` 小样本复跑，共 128 条预测，并与全量 `batch=64` 文件的对应前 128 条逐项比较。

结果：

| 项目 | 数值 |
|---|---:|
| 比较预测行数 | 128 |
| batch=1 分布 | NO=116, YES=12 |
| batch=64 同窗口分布 | NO=116, YES=12 |
| answer 变化条数 | 0 |

结论：4B 的强 `NO` 倾向不是 batch size 造成的。

## 9. Answer-Only Prompt 诊断

对前 32 个 respondents 做了 answer-only 小样本诊断，共 128 条预测。该诊断保留同一模型、同一 strict no-actions 数据窗口和同一批量大小，但将输出要求简化为只返回 `{"answer": "YES"}` 或 `{"answer": "NO"}`，不再要求 `confidence`。

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Prediction Distribution |
|---|---:|---:|---:|---:|---|
| D0 | 32 | 0.6250 | 0.3846 | 0.5000 | NO=32 |
| D1 | 32 | 0.5625 | 0.3600 | 0.4500 | NO=30, YES=2 |
| D2 | 32 | 0.6875 | 0.6537 | 0.6500 | NO=22, YES=10 |
| D3 | 32 | 0.6562 | 0.6267 | 0.6250 | NO=21, YES=11 |

与全量主实验同窗口前 128 条比较：

| 项目 | 主实验同窗口 | Answer-only |
|---|---:|---:|
| 总分布 | NO=116, YES=12 | NO=105, YES=23 |
| answer 变化条数 | - | 11 |

结论：去掉 `confidence` 和较严格的 JSON schema 后，4B 会多预测一些 `YES`，但仍然偏向 `NO`。因此主实验中的强 `NO` 倾向不是单纯由 batch size 或 confidence 字段造成。

## 10. Label Order 诊断

对同一前 32 个 respondents 做了标签顺序小样本诊断，共 128 条预测。该诊断保留主实验 JSON 输出格式和 `confidence` 要求，只将目标问题的 allowed answers 从原始顺序改为 `["NO", "YES"]`。

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Prediction Distribution |
|---|---:|---:|---:|---:|---|
| D0 | 32 | 0.6250 | 0.3846 | 0.5000 | NO=32 |
| D1 | 32 | 0.6562 | 0.5883 | 0.5917 | NO=25, YES=7 |
| D2 | 32 | 0.6250 | 0.6113 | 0.6167 | NO=18, YES=14 |
| D3 | 32 | 0.6250 | 0.6190 | 0.6333 | NO=16, YES=16 |

与主实验同窗口和 answer-only 诊断比较：

| 版本 | 总分布 |
|---|---:|
| 主实验同窗口 | NO=116, YES=12 |
| Answer-only | NO=105, YES=23 |
| Label order `NO, YES` | NO=91, YES=37 |

逐项比较中，label-order 诊断相对主实验同窗口有 25/128 条 answer 变化，相对 answer-only 诊断有 14/128 条 answer 变化。

结论：4B 对 `Allowed answers` 的标签顺序明显敏感。当前 4B 主实验偏 `NO` 不能简单解释为真实规模效应；更可能是当前 prompt/schema 与模型判别偏置共同作用。后续如果继续比较 4B 或更大模型，建议固定一个顺序鲁棒的提示模板，或在主实验中加入标签顺序平衡/双向平均策略。


# FEMA 2017 Qwen3.5-2B Strict No-Actions Run

生成日期：2026-06-23  
模型：`Qwen3.5-2B`  
权重来源：ModelScope  
regime：`main`  
batch size：32  
数据口径：`strict_no_actions`

## 1. 运行产物

- Predictions: `outputs/main_experiments/strict_no_actions/fema2017_qwen35_2b_strict_no_actions_main_20260623T_batch32.jsonl`
- Metrics: `outputs/main_experiments/strict_no_actions/fema2017_qwen35_2b_strict_no_actions_main_20260623T_batch32_metrics.json`
- Data: `data/processed/fema2017_household_plan_strict_no_actions.jsonl`
- Mapping: `configs/fema2017_household_plan_mapping_strict_no_actions.json`

预测行数：

| 项目 | 数值 |
|---|---:|
| respondents | 5,023 |
| disclosure levels | 4 |
| prediction rows | 20,092 |

## 2. 主指标

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Mean Confidence | Prediction Distribution |
|---|---:|---:|---:|---:|---:|---|
| D0 | 5,023 | 0.5353 | 0.3487 | 0.5000 | 0.4998 | NO=5,023 |
| D1 | 5,023 | 0.5451 | 0.4951 | 0.5255 | 0.6345 | NO=3,914, YES=1,109 |
| D2 | 5,023 | 0.6295 | 0.6216 | 0.6224 | 0.7692 | NO=3,058, YES=1,965 |
| D3 | 5,023 | 0.6373 | 0.6352 | 0.6352 | 0.7369 | NO=2,709, YES=2,314 |

## 3. 相对 Qwen3.5-0.8B Strict 的变化

| Disclosure | Accuracy Δ | Macro-F1 Δ | Balanced Accuracy Δ |
|---|---:|---:|---:|
| D0 | +0.0703 | +0.0268 | -0.0000 |
| D1 | +0.0530 | +0.0371 | +0.0131 |
| D2 | +0.0768 | +0.1095 | +0.0465 |
| D3 | +0.1320 | +0.2210 | +0.0994 |

## 4. 2B 内部披露增量

| 对比 | Accuracy Δ | Macro-F1 Δ | Balanced Accuracy Δ |
|---|---:|---:|---:|
| D1 - D0 | +0.0098 | +0.1465 | +0.0255 |
| D2 - D1 | +0.0844 | +0.1265 | +0.0969 |
| D3 - D2 | +0.0078 | +0.0136 | +0.0127 |
| D3 - D0 | +0.1019 | +0.2866 | +0.1352 |

## 5. 混淆矩阵

| Disclosure | True NO -> Pred NO | True NO -> Pred YES | True YES -> Pred NO | True YES -> Pred YES |
|---|---:|---:|---:|---:|
| D0 | 2,689 | 0 | 2,334 | 0 |
| D1 | 2,159 | 530 | 1,755 | 579 |
| D2 | 1,943 | 746 | 1,115 | 1,219 |
| D3 | 1,788 | 901 | 921 | 1,413 |

## 6. 结论

`Qwen3.5-2B` 在 strict no-actions 口径下显著优于 `Qwen3.5-0.8B`，尤其在 D2 和 D3 上提升明显。

关键观察：

1. D0 全部预测为 `NO`，Balanced Accuracy 仍等于 0.5，说明最小信息层仍是默认答案行为。
2. D1 开始出现有效 `YES` 预测，Macro-F1 明显提升。
3. D2 带来最大增量，说明风险、经验、资源和通信上下文在严格无目标邻近变量口径下仍有实质预测价值。
4. D3 不再像 0.8B 那样下降，而是继续小幅提升，表明 2B 模型更能利用额外约束和上下文变量。

本轮结果支持继续做 Qwen3.5 dense scaling：下一步可测试 `Qwen3.5-4B`，如果显存受限，可继续使用较小 batch size 或等待 vLLM 进程释放显存。

## Label Order 诊断

对前 32 个 respondents 做了标签顺序小样本诊断，共 128 条预测。该诊断保留主实验 JSON 输出格式和 `confidence` 要求，只将目标问题的 allowed answers 从原始顺序改为 `["NO", "YES"]`。

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Prediction Distribution |
|---|---:|---:|---:|---:|---|
| D0 | 32 | 0.6250 | 0.3846 | 0.5000 | NO=32 |
| D1 | 32 | 0.3750 | 0.3651 | 0.4333 | NO=8, YES=24 |
| D2 | 32 | 0.7188 | 0.7163 | 0.7417 | NO=15, YES=17 |
| D3 | 32 | 0.4062 | 0.3764 | 0.4917 | NO=5, YES=27 |

与主实验同窗口前 128 条比较：

| 版本 | 总分布 |
|---|---:|
| 主实验同窗口 | NO=91, YES=37 |
| Label order `NO, YES` | NO=60, YES=68 |

逐项比较中，label-order 诊断相对主实验同窗口有 31/128 条 answer 变化。

结论：2B 虽然是当前 strict no-actions 主实验下表现最好的模型，但同样存在明显标签顺序敏感性。后续模型比较应增加标签顺序鲁棒性诊断，或采用双顺序/平衡标签顺序协议。


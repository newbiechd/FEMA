# FEMA 2017 Strict No-Actions Ablation

生成日期：2026-06-22  
模型：`Qwen3.5-0.8B`  
权重来源：ModelScope  
regime：`main`  
batch size：128

## 1. Ablation 目的

本实验用于检验上一轮 D2 提升是否主要依赖目标邻近的准备行为/资源变量。

基线实验：

`outputs/main_experiments/clean_main/fema2017_qwen35_08b_clean_main_20260622T081516Z.jsonl`

本轮严格 ablation：

`outputs/main_experiments/strict_no_actions/fema2017_qwen35_08b_strict_no_actions_main_20260622T_ablation.jsonl`

## 2. 变量移除

基于：

`configs/fema2017_household_plan_mapping_clean.json`

新增严格映射：

`configs/fema2017_household_plan_mapping_strict_no_actions.json`

从 D2 移除的目标邻近原始变量：

| 变量 | 移除原因 |
|---|---|
| `B3A` | 准备/演练行为，目标邻近 |
| `B3B` | 准备/演练行为，目标邻近 |
| `B3C` | 准备/演练行为，目标邻近 |
| `B3D` | 准备/演练行为，目标邻近 |
| `B8` | 预警/通知知识，准备资源邻近 |
| `B9` | 应急物资变量，目标邻近 |
| `B9_1` | 应急物资后续变量，目标邻近 |

保留的 D2 变量：

`A1`, `B1_1REC`, `B1_2_T_C01`, `B1_3_T_C01`, `B10`, `GENEXP1`, `GENEXP11`, `C1`, `C2`

样本口径保持不变：

| 项目 | 数值 |
|---|---:|
| respondents | 5,023 |
| prediction rows | 20,092 |
| `YES` | 2,334 |
| `NO` | 2,689 |

## 3. Strict Ablation 指标

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Mean Confidence | Prediction Distribution |
|---|---:|---:|---:|---:|---:|---|
| D0 | 5,023 | 0.4651 | 0.3219 | 0.5000 | 0.0000 | NO=26, YES=4,997 |
| D1 | 5,023 | 0.4921 | 0.4580 | 0.5124 | 0.0013 | NO=1,074, YES=3,949 |
| D2 | 5,023 | 0.5527 | 0.5121 | 0.5759 | 0.0195 | NO=886, YES=4,137 |
| D3 | 5,023 | 0.5053 | 0.4143 | 0.5358 | 0.0403 | NO=354, YES=4,669 |

## 4. 相对 Clean Main 的变化

| Disclosure | Accuracy Δ | Macro-F1 Δ | Balanced Accuracy Δ |
|---|---:|---:|---:|
| D0 | +0.0002 | +0.0007 | +0.0002 |
| D1 | +0.0022 | +0.0019 | +0.0023 |
| D2 | +0.0110 | +0.0331 | +0.0068 |
| D3 | +0.0086 | +0.0233 | +0.0070 |

## 5. Strict Ablation 内部增量

| 对比 | Accuracy Δ | Macro-F1 Δ | Balanced Accuracy Δ |
|---|---:|---:|---:|
| D1 - D0 | +0.0271 | +0.1361 | +0.0124 |
| D2 - D1 | +0.0605 | +0.0541 | +0.0635 |
| D3 - D2 | -0.0474 | -0.0979 | -0.0401 |
| D3 - D0 | +0.0402 | +0.0924 | +0.0358 |

## 6. 混淆矩阵

| Disclosure | True NO -> Pred NO | True NO -> Pred YES | True YES -> Pred NO | True YES -> Pred YES |
|---|---:|---:|---:|---:|
| D0 | 14 | 2,675 | 12 | 2,322 |
| D1 | 606 | 2,083 | 468 | 1,866 |
| D2 | 664 | 2,025 | 222 | 2,112 |
| D3 | 279 | 2,410 | 75 | 2,259 |

## 7. 结论

严格移除 D2 中的目标邻近准备行为/资源变量后，模型表现没有下降，反而在 D2 和 D3 上略有提升。

这说明上一轮 D2 的收益不依赖这些目标邻近变量。更准确地说，对 `Qwen3.5-0.8B` 而言，移除这些变量后模型减少了一部分 `YES` 偏置，`NO` 类识别有所改善，因此 Macro-F1 提升更明显。

关键解释：

1. D2 的有效信号可能主要来自灾害风险、经验、保险/资源、通信上下文等非目标邻近变量。
2. 被移除的准备行为/物资变量对小模型可能不是稳定帮助，反而可能触发默认 `YES` 倾向。
3. D3 仍然低于 D2，说明 D3 额外变量在严格版本中仍未提供增量收益。

建议后续主实验优先使用严格无目标邻近变量版本，或者至少将其作为主稳健性结果报告。

# FEMA 2017 Household Emergency Plan Prediction

首轮真实实验结果报告  
生成日期：2026-06-22  
实验批次：`fema2017_qwen35_08b_clean_main_20260622T081516Z`

## 1. 实验目的

本轮实验用于检验轻量本地模型 `Qwen3.5-0.8B` 是否能在 FEMA 2017 National Household Survey 数据上，随着受访者信息逐步披露，提升对家庭应急计划变量 `B4` 的预测能力。

目标变量：

`B4`: Has your household developed and discussed an emergency plan that includes instructions for household members about where to go and what to do in the event of a local disaster?

目标答案被二分类为：

| Label | 含义 |
|---|---|
| `YES` | 家庭已经制定并讨论应急计划 |
| `NO` | 家庭没有制定并讨论应急计划 |

`(DK)` 与 `(Refused)` 被排除。

## 2. 数据与样本

原始数据目录：

`data/raw/fema/fema_national-household-survey-data_2017/`

主要原始文件：

- `fema_national-household-survey-data_2017.xlsx`
- `fema_national-household-survey-data-codebook-with-weighting-overview_2017.xlsx`
- `fema_national-household-survey-survey-instrument_2017.pdf`
- `fema_national-household-survey-toplines_2017.xlsx`
- `fema_national-household-survey-executive-summary_2017.pdf`

处理后数据：

- CSV: `data/processed/fema2017_nhs.csv`
- 实验 JSONL: `data/processed/fema2017_household_plan_clean.jsonl`
- 映射配置: `configs/fema2017_household_plan_mapping_clean.json`

样本概况：

| 项目 | 数值 |
|---|---:|
| 原始 respondent 数 | 5,042 |
| 有效实验 respondent 数 | 5,023 |
| `YES` | 2,334 |
| `NO` | 2,689 |
| 重复 respondent ID | 0 |
| D0-D3 非空情况 | 全部 5,023 条 |

结论：2017 年数据满足当前实验设计的首轮真实实验条件。

## 3. 披露层级

本轮使用清理后的无派生 D3 映射：

| 层级 | 名称 | 变量说明 |
|---|---|---|
| D0 | Minimal | 基础人口统计、地区、语言等最小信息 |
| D1 | Demographic + socioeconomic | 收入、教育、住房、家庭结构、年龄等 |
| D2 | Risk + resources | 灾害经历、风险感知、资源、保险、交通、准备行为/资源等 |
| D3 | Full profile, cleaned | 额外家庭约束、通信方式、抽样/地区上下文等；已移除派生 D3 变量 |

清理后的 D3 保留变量：

| 变量 | 处理 |
|---|---|
| `D4A` | 保留 |
| `D4B` | 保留 |
| `D7` | 保留 |
| `D9` | 保留 |
| `HAZPROF1` | 保留 |
| `ZIPMATCH` | 保留 |

D3 中移除的派生变量：

| 变量 | 移除原因 |
|---|---|
| `Perceived_Risk` | 派生风险变量，可能编码分析者解释 |
| `Drilled` | 准备行为摘要，目标邻近 |
| `Prepare_Intentions` | 准备阶段/意向摘要，高泄漏风险 |
| `Hazard_Prepare_Intentions` | 灾种特定准备意向摘要，高泄漏风险 |

注意：D2 仍保留 `B3A-B3D`, `B8`, `B9`, `B9_1` 等原始准备行为/资源变量。这些不是派生标签，但与 `B4` 存在目标邻近关系，建议后续做更严格的 ablation。

## 4. 模型与运行配置

模型：

| 项目 | 值 |
|---|---|
| model_id | `Qwen3.5-0.8B` |
| 权重来源 | ModelScope |
| provider_model | `modelscope:Qwen/Qwen3.5-0.8B` |
| 本地权重目录 | `models/modelscope/Qwen/Qwen3___5-0___8B` |
| provider | `local-transformers` |
| architecture | dense |
| total parameters | 0.8B |
| active parameters | 0.8B |

运行配置：

| 参数 | 值 |
|---|---|
| regime | `main` |
| thinking | `false` |
| temperature | 0 |
| top_p | 1.0 |
| max_output_tokens | 128 |
| seed | 42 |
| response format | JSON schema |
| batch size | 128 |
| backend | `local-transformers-batch` |
| GPU | 本地 CUDA 可用 |

输出文件：

- Predictions: `outputs/main_experiments/clean_main/fema2017_qwen35_08b_clean_main_20260622T081516Z.jsonl`
- Metrics: `outputs/main_experiments/clean_main/fema2017_qwen35_08b_clean_main_20260622T081516Z_metrics.json`

预测行数：

| 项目 | 数值 |
|---|---:|
| respondents | 5,023 |
| disclosure levels | 4 |
| expected prediction rows | 20,092 |
| actual prediction rows | 20,092 |

## 5. 主指标结果

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Mean Confidence | Prediction Distribution |
|---|---:|---:|---:|---:|---:|---|
| D0 | 5,023 | 0.4649 | 0.3212 | 0.4999 | 0.0000 | NO=23, YES=5,000 |
| D1 | 5,023 | 0.4899 | 0.4561 | 0.5101 | 0.0007 | NO=1,081, YES=3,942 |
| D2 | 5,023 | 0.5417 | 0.4790 | 0.5691 | 0.0049 | NO=591, YES=4,432 |
| D3 | 5,023 | 0.4967 | 0.3910 | 0.5288 | 0.0602 | NO=241, YES=4,782 |

## 6. 增量效果

| 对比 | Accuracy Δ | Macro-F1 Δ | Balanced Accuracy Δ |
|---|---:|---:|---:|
| D1 - D0 | +0.0251 | +0.1349 | +0.0102 |
| D2 - D1 | +0.0518 | +0.0229 | +0.0590 |
| D3 - D2 | -0.0450 | -0.0880 | -0.0403 |
| D3 - D0 | +0.0319 | +0.0698 | +0.0289 |

主要观察：

1. D2 是本轮实验表现最好的披露层级。
2. 从 D0 到 D1，Macro-F1 明显提升，说明人口统计和社会经济变量帮助模型减少极端单边预测。
3. 从 D1 到 D2，Accuracy 和 Balanced Accuracy 继续提升，说明风险与资源信息对预测 `B4` 有实质贡献。
4. 从 D2 到 D3，三项主指标全部下降，说明清理后的 D3 变量没有带来额外收益，反而可能引入噪声或上下文干扰。

## 7. 混淆矩阵

表中行是真实标签，列是模型预测。

| Disclosure | True NO -> Pred NO | True NO -> Pred YES | True YES -> Pred NO | True YES -> Pred YES |
|---|---:|---:|---:|---:|
| D0 | 12 | 2,677 | 11 | 2,323 |
| D1 | 604 | 2,085 | 477 | 1,857 |
| D2 | 489 | 2,200 | 102 | 2,232 |
| D3 | 201 | 2,488 | 40 | 2,294 |

偏置观察：

- D0 几乎总是预测 `YES`，对 `NO` 类识别能力很弱。
- D1 显著增加 `NO` 预测数量，但也带来更多 `YES -> NO` 错误。
- D2 的 `YES` 召回很高，同时 `NO` 识别仍然有限。
- D3 再次向 `YES` 偏移，导致 Macro-F1 和 Balanced Accuracy 下降。

## 8. 解释与初步结论

本轮结果支持一个谨慎结论：

`Qwen3.5-0.8B` 可以从 FEMA 2017 的渐进式披露信息中获得有限收益，尤其是在加入 D2 风险与资源信息后，表现达到本轮最佳。但该轻量模型存在明显的 `YES` 默认答案偏置，对 `NO` 类的识别不稳定，因此不宜只使用 Accuracy 评价模型表现。

推荐主报告优先使用：

- Macro-F1
- Balanced Accuracy
- 分层 prediction distribution
- 混淆矩阵

不建议仅报告 Accuracy。

D3 下降的可能原因：

1. 清理后的 D3 变量本身预测力较弱。
2. 额外上下文增加了小模型解析负担。
3. D3 中的采样/数据质量变量可能不直接对应家庭应急计划行为。
4. `Qwen3.5-0.8B` 容量较小，对长输入和弱信号变量的稳定利用能力有限。

## 9. 泄漏风险状态

当前主实验已完成 D3 派生变量泄漏审查，并使用清理版本：

`configs/fema2017_household_plan_mapping_clean.json`

本轮主结果不包含以下高风险派生变量：

- `Perceived_Risk`
- `Drilled`
- `Prepare_Intentions`
- `Hazard_Prepare_Intentions`

残余风险：

D2 中仍包含若干原始准备行为/资源变量，例如 `B3A-B3D`, `B8`, `B9`, `B9_1`。这些变量并非从 `B4` 派生，但与目标概念相近。为了增强论文中的因果解释和稳健性，应追加一个更严格版本：移除 D2 中的目标邻近准备行为变量，只保留人口统计、社会经济、灾害经历、风险、资源和约束类信息。

## 10. 下一步建议

优先级 1：做严格无目标邻近变量 ablation。

建议新建配置：

`configs/fema2017_household_plan_mapping_strict_no_actions.json`

拟移除 D2 变量：

- `B3A`
- `B3B`
- `B3C`
- `B3D`
- `B8`
- `B9`
- `B9_1`

目的：检验 D2 的收益是否主要来自目标邻近的准备行为/资源变量。

优先级 2：运行更大 Qwen3.5 模型。

建议下一批模型：

- `Qwen3.5-2B`
- `Qwen3.5-4B`
- 如果显存允许，再测试 `Qwen3.5-9B`

目的：判断 D3 下降是否是 0.8B 小模型容量不足导致。

优先级 3：增加 prompt / calibration ablation。

当前模型输出 confidence 大多接近 0，说明置信度字段没有被可靠校准。主实验可以保留原始输出，但后续应测试：

- 更明确的 confidence 定义
- 只强制 `answer`，不要求 confidence
- few-shot JSON 输出示例

## 11. 报告结论

2017 FEMA 数据已经可以支撑当前实验设计的首轮真实实验。基于 `Qwen3.5-0.8B` 的本地 ModelScope 权重，完整 5,023 人、D0-D3 四层披露实验已经成功完成。

首轮结果显示：D2 风险与资源信息带来最明显收益，D3 清理后没有进一步提升，且模型整体存在强 `YES` 偏置。下一步应先进行严格无目标邻近变量 ablation，再扩展到更大的 Qwen3.5 模型，以区分变量设计效应和模型容量效应。

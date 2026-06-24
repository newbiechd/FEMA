# 2026 LLM 模型分组与实验设计方案

> 版本日期：2026-06-15  
> 适用场景：FEMA / 灾害准备问卷模拟、渐进式信息披露实验、LLM 社会科学预测实验  
> 核心目标：以 Qwen3.5 系列为 size-scaling 主轴，并横向比较 2026 年发布的 frontier / open-weight 模型，同时保留 fully open / training-data-transparent 模型作为透明性基线。

---

## 0. 口径定义

本文采用严格的 **2026 发布口径**：

> 模型的首次官方发布、权重公开、官方模型卡上线时间在 **2026-01-01 至 2026-06-15** 之间。

以下情况不计入严格 2026 主实验：

1. 模型本身 2025 年发布，但 2026 年被聚合平台接入；
2. 模型页 2026 年更新过，但首次发布早于 2026；
3. 仅 API 升级或 provider 接入，不代表模型本身是 2026 模型。

---

## 1. 需要剔除或重分类的模型

| 原拟模型 | 处理 | 原因 | 建议替代 / 归属 |
|---|---|---|---|
| `Llama-4-Maverick` | 剔除主实验 | Llama 4 Scout / Maverick 首次发布于 2025，不符合严格 2026 口径。 | 放入“非严格历史强基线附录”。 |
| `Mistral-Large-3` | 剔除主实验 | 发布时间为 2025 年末，不符合严格 2026 口径。 | 用 `Mistral-Medium-3.5` 或 `Mistral-Small-4` 替代。 |
| `Phi-4-reasoning-plus` | 剔除主实验 | Phi-4 reasoning 系列主体不是 2026 首发。 | 纯文本主实验不建议放 Phi；如做多模态附录，可考虑 2026 的 Phi-4 reasoning vision。 |
| `allenai/Olmo-3.1-32B-Instruct` | 严格主实验剔除，但建议附录保留 | 不是严格 2026 首发，但它是重要的 fully open 32B instruct baseline。 | 放入“透明性敏感性分析 / 非严格附录”。 |
| `Kimi-K2.7-Code` | 不因日期剔除，但重分类 | 2026 新模型，但定位是 coding-focused agentic model，不适合作为普通问卷模拟主模型。 | 主实验使用 `Kimi-K2.6`；`Kimi-K2.7-Code` 放 coding / agent 子实验。 |

---

## 2. 最终模型池总览

严格 2026 主实验建议控制在 **20 个模型** 左右：

```text
Qwen3.5 scaling 主轴：8 个
Qwen3.6 最新补充：2 个
2026 frontier / open-weight 横向组：9 个
strict-2026 transparency baseline：1 个
```

完整主实验模型清单：

```text
# A. Qwen3.5 scaling
Qwen3.5-0.8B
Qwen3.5-2B
Qwen3.5-4B
Qwen3.5-9B
Qwen3.5-27B
Qwen3.5-35B-A3B
Qwen3.5-122B-A10B
Qwen3.5-397B-A17B

# B. Qwen3.6 version-update group
Qwen3.6-27B
Qwen3.6-35B-A3B

# C. 2026 frontier / open-weight horizontal comparison
DeepSeek-V4-Pro
GLM-5.1
MiniMax-M3
Kimi-K2.6
MiMo-V2.5
Gemma-4-31B-it
Gemma-4-26B-A4B-it
Mistral-Medium-3.5
Mistral-Small-4

# D. strict-2026 transparency baseline
OLMo Hybrid 7B Instruct / DPO
```

---

## 3. 实验组设计

### Group 1：Qwen3.5 dense scaling

**研究问题：** 同一模型家族、同一代模型中，dense 参数量增加是否提升模型对渐进式披露信息的利用能力？

| 模型 | 架构 | 主模式 | 副模式 |
|---|---|---|---|
| `Qwen3.5-0.8B` | dense | non-thinking | thinking，可选小样本 |
| `Qwen3.5-2B` | dense | non-thinking | thinking，可选小样本 |
| `Qwen3.5-4B` | dense | non-thinking | thinking，可选小样本 |
| `Qwen3.5-9B` | dense | non-thinking | thinking |
| `Qwen3.5-27B` | dense | non-thinking | thinking |

主结果只用 **non-thinking**。Thinking 只作为 ablation，不和主结果混排。

---

### Group 2：Qwen3.5 MoE scaling

**研究问题：** 对 MoE 模型而言，total parameters 和 active parameters 哪个更能解释模型表现？

| 模型 | 架构 | total params 口径 | active params 口径 | 主模式 | 副模式 |
|---|---|---:|---:|---|---|
| `Qwen3.5-35B-A3B` | MoE | 35B 级 | 3B 级 | non-thinking | thinking |
| `Qwen3.5-122B-A10B` | MoE | 122B 级 | 10B 级 | non-thinking | thinking |
| `Qwen3.5-397B-A17B` | MoE | 397B 级 | 17B 级 | non-thinking | thinking |

这一组必须至少报告两类 scaling 曲线：

1. x 轴 = total parameters；
2. x 轴 = active parameters。

否则 `397B-A17B` 会被误读为 397B dense 级别模型。

---

### Group 3：Qwen3.5 vs Qwen3.6 版本更新组

**研究问题：** 在相近规模和结构下，Qwen3.6 是否比 Qwen3.5 更能利用披露信息？

| 对照 | 比较目的 |
|---|---|
| `Qwen3.5-27B` vs `Qwen3.6-27B` | dense 同规模版本更新效应 |
| `Qwen3.5-35B-A3B` vs `Qwen3.6-35B-A3B` | MoE 同规模版本更新效应 |

这一组应该单独分析，不能并入 Qwen3.5 scaling 曲线。

---

### Group 4：2026 frontier / open-weight 横向组

**研究问题：** 在 2026 最新开放权重 / 可调用 frontier 模型中，谁在目标任务上表现最好？

| 模型 | 系列 | 架构 | 主要定位 | 主实验模式 | 副实验模式 |
|---|---|---|---|---|---|
| `DeepSeek-V4-Pro` | DeepSeek | MoE | large frontier / reasoning | non-thinking | thinking |
| `GLM-5.1` | GLM / Z.ai | MoE | agentic / engineering | direct | 若平台支持 reasoning，则 ablation |
| `MiniMax-M3` | MiniMax | MoE | long-context / agentic / multimodal | non-thinking / direct | thinking，如 provider 支持 |
| `Kimi-K2.6` | Moonshot / Kimi | MoE | general agentic / multimodal | instant / direct | thinking，如 provider 支持 |
| `MiMo-V2.5` | Xiaomi MiMo | MoE | omnimodal / long-context | direct | thinking，如 provider 支持 |
| `Gemma-4-31B-it` | Google Gemma | dense | dense open-weight 对照 | direct | 不强行开 thinking |
| `Gemma-4-26B-A4B-it` | Google Gemma | MoE | 小 active MoE 对照 | direct | 不强行开 thinking |
| `Mistral-Medium-3.5` | Mistral | dense | high-capability dense 对照 | direct | reasoning effort，如 API 支持 |
| `Mistral-Small-4` | Mistral | MoE | 小 active MoE / reasoning 对照 | direct | reasoning mode，如 API 支持 |

预算有限时，删减顺序建议：

```text
先删 Mistral-Small-4
再删 Gemma-4-26B-A4B-it
保留 Gemma-4-31B-it 和 Mistral-Medium-3.5
```

可选补充：

```text
DeepSeek-V4-Flash      # 若需要 13B active 级别对照
MiMo-V2.5-Pro          # 若预算允许，作为高 active MiMo 版本
Kimi-K2.7-Code         # 只用于 coding / agent 子实验
```

---

### Group 5：透明性基线组

**研究问题：** fully open / 训练数据透明模型与 frontier open-weight 模型之间的差距有多大？

严格 2026 主文：

| 模型 | 是否 strict 2026 | 是否 fully open | 用途 |
|---|---:|---:|---|
| `OLMo Hybrid 7B Instruct / DPO` | 是 | 是 | strict-2026 transparency baseline |

非严格但建议附录保留：

| 模型 | 是否 strict 2026 | 是否 fully open | 用途 |
|---|---:|---:|---|
| `allenai/Olmo-3.1-32B-Instruct` | 否 | 是 | 32B fully open instruct sensitivity baseline |
| `allenai/Olmo-3.1-32B-Think` | 否 | 是 | 32B fully open thinking sensitivity baseline |
| `Luciole-23B-Base` | 是 | 高 | base-only transparency reference，不与 instruct 模型直接同场比较 |

推荐论文表述：

> We include OLMo Hybrid 7B as the strict-2026 fully open baseline. We further report OLMo-3.1-32B-Instruct in a non-strict transparency appendix because it is one of the most relevant fully open 32B instruct baselines, despite its initial release being outside the strict 2026 window.

---

## 4. Thinking 模式设计

### 4.1 总原则

主实验建议：

```text
主实验：thinking off / direct answer
副实验：thinking-on ablation
```

理由：

1. 你的核心问题是模型是否能利用披露变量，而不是谁生成了更长推理；
2. thinking 模式会改变 token budget、延迟、输出风格和隐性推理计算量；
3. 若把 thinking-on 和 thinking-off 模型混在一个排行榜中，公平性会受到质疑；
4. 对社会科学问卷模拟，主实验更应关注结构化、稳定、可复现的最终预测。

### 4.2 模型组对应的 thinking 策略

| 模型组 | 主实验 | 副实验 |
|---|---|---|
| Qwen3.5 dense | thinking off | thinking on |
| Qwen3.5 MoE | thinking off | thinking on |
| Qwen3.6 | thinking off | thinking on |
| DeepSeek-V4-Pro | non-thinking | thinking |
| GLM-5.1 | direct / non-thinking，如 API 支持 | reasoning，如 API 支持 |
| MiniMax-M3 | non-thinking / direct | thinking，如 provider 支持 |
| Kimi-K2.6 | instant / direct | thinking，如 provider 支持 |
| MiMo-V2.5 | direct | thinking，如 provider 支持 |
| Gemma-4-31B / 26B-A4B | direct only | 不强行开 thinking |
| Mistral-Medium-3.5 | direct | reasoning effort，如 API 支持 |
| Mistral-Small-4 | direct | reasoning mode，如 API 支持 |
| OLMo Hybrid | Instruct / DPO checkpoint | Think checkpoint 作为单独模型 |

### 4.3 Qwen3.5 / Qwen3.6 特别设置

Qwen 系列如果支持 chat template 控制，应优先使用显式参数，而不是在 prompt 里写 `/think` 或 `/nothink`。

主实验：

```python
extra_body = {
    "chat_template_kwargs": {
        "enable_thinking": False
    }
}
temperature = 0
top_p = 1.0
max_output_tokens = 128
```

Thinking ablation：

```python
extra_body = {
    "chat_template_kwargs": {
        "enable_thinking": True
    }
}
temperature = 0.2
top_p = 0.95
max_reasoning_tokens = 2048
max_output_tokens = 128
```

---

## 5. Decoding / sampling 设置

建议设置三套 regime。主文只报告 Regime 1；Regime 2 和 Regime 3 用于稳健性分析。

---

### Regime 1：主实验，确定性 direct prediction

用于所有模型、所有 respondent profile、所有 disclosure level。

```json
{
  "thinking": false,
  "temperature": 0,
  "top_p": 1.0,
  "frequency_penalty": 0,
  "presence_penalty": 0,
  "max_output_tokens": 128,
  "n": 1,
  "seed": 42,
  "tools": false,
  "response_format": "json_schema"
}
```

如果某个平台不允许 `temperature=0`，改用：

```json
{
  "temperature": 0.01
}
```

主实验不要让模型解释原因，只让模型输出最终结构化预测。

示例输出：

```json
{
  "answer": "yes",
  "confidence": 0.73
}
```

或多选题：

```json
{
  "answer": "B",
  "confidence": 0.64
}
```

---

### Regime 2：低温随机鲁棒性

用于检查主结果是否对采样敏感。

```json
{
  "thinking": false,
  "temperature": 0.2,
  "top_p": 0.9,
  "frequency_penalty": 0,
  "presence_penalty": 0,
  "max_output_tokens": 128,
  "n": 5,
  "seed": [1, 2, 3, 4, 5],
  "tools": false,
  "response_format": "json_schema"
}
```

每个 `respondent × disclosure level × model` 跑 5 次，记录：

```text
majority answer
answer distribution
mean confidence
entropy / disagreement
```

这一组可回答：

1. 模型输出是否稳定；
2. 信息披露增加后，模型不确定性是否下降；
3. 小模型是否更容易因采样而出现答案波动。

---

### Regime 3：thinking-on ablation

只用于支持 thinking / reasoning 的模型，不用于所有模型。

```json
{
  "thinking": true,
  "temperature": 0.2,
  "top_p": 0.95,
  "frequency_penalty": 0,
  "presence_penalty": 0,
  "max_reasoning_tokens": 2048,
  "max_output_tokens": 128,
  "n": 1,
  "seed": 42,
  "tools": false,
  "response_format": "json_schema"
}
```

如果是超大模型，预算允许时可以增加一个高 reasoning budget 条件：

```json
{
  "max_reasoning_tokens": 4096
}
```

但主 ablation 建议统一使用 `2048`，否则会变成 inference-time compute 不公平比较。

注意：

1. 不评分 chain-of-thought；
2. 只评分最终 JSON；
3. 若模型返回 `<think>...</think>`，实验脚本应删除思考内容，只保留 final answer；
4. 若平台不提供显式 thinking 参数，不要用 prompt 写“请深入思考”来模拟 thinking，因为这会引入 prompt engineering 变量。

---

### Regime 4：模型官方推荐参数，仅放附录

部分模型官方推荐的生成参数更适合通用聊天或创意生成，不适合主实验的确定性预测。

| 用途 | 是否使用官方推荐参数 |
|---|---|
| 主实验 | 不使用 |
| 稳健性附录 | 可使用 |
| 模型展示案例 | 可使用 |
| 可复现统计分析 | 不建议使用 |

---

## 6. Prompt 与输出格式建议

### 6.1 主实验 prompt 原则

主实验 prompt 应尽量避免以下内容：

1. “请逐步推理”；
2. “请解释你的判断”；
3. “请扮演某类专家”；
4. “请根据常识合理猜测”；
5. 暗示目标答案方向的描述。

推荐采用中性模板：

```text
You are given a respondent profile from a disaster preparedness survey.
Your task is to predict the respondent's answer to the target survey question.
Use only the information provided.
Return JSON only.

Respondent profile:
{profile_fields}

Target question:
{question_text}

Allowed answers:
{answer_options}

Return exactly:
{
  "answer": "...",
  "confidence": 0.0
}
```

中文任务可用：

```text
你将看到一名受访者在灾害准备问卷中的背景信息。
你的任务是预测该受访者对目标问题的回答。
只能使用已提供的信息。
只返回 JSON，不要解释。

受访者信息：
{profile_fields}

目标问题：
{question_text}

可选答案：
{answer_options}

请严格返回：
{
  "answer": "...",
  "confidence": 0.0
}
```

### 6.2 JSON schema 建议

二分类问题：

```json
{
  "type": "object",
  "properties": {
    "answer": {
      "type": "string",
      "enum": ["yes", "no"]
    },
    "confidence": {
      "type": "number",
      "minimum": 0,
      "maximum": 1
    }
  },
  "required": ["answer", "confidence"],
  "additionalProperties": false
}
```

多选题：

```json
{
  "type": "object",
  "properties": {
    "answer": {
      "type": "string",
      "enum": ["A", "B", "C", "D"]
    },
    "confidence": {
      "type": "number",
      "minimum": 0,
      "maximum": 1
    }
  },
  "required": ["answer", "confidence"],
  "additionalProperties": false
}
```

Likert 题：

```json
{
  "type": "object",
  "properties": {
    "answer": {
      "type": "integer",
      "minimum": 1,
      "maximum": 5
    },
    "confidence": {
      "type": "number",
      "minimum": 0,
      "maximum": 1
    }
  },
  "required": ["answer", "confidence"],
  "additionalProperties": false
}
```

---

## 7. 渐进式信息披露设计

建议每个受访者构造 4 个 disclosure condition。

| 层级 | 名称 | 输入信息 |
|---|---|---|
| D0 | Minimal | 最少变量，例如年龄、性别、地区，或仅最基础人口统计信息。 |
| D1 | Demographic + socioeconomic | 加收入、教育、住房、家庭结构等基本社会经济变量。 |
| D2 | Risk + resources | 加灾害暴露、风险感知、保险、交通、储备资源等。 |
| D3 | Full profile | 给所有可观测变量，但不泄露目标答案。 |

每个模型都跑：

```text
D0, D1, D2, D3
```

主要分析对象不是单纯“谁准确率最高”，而是：

```text
D1 - D0 improvement
D2 - D1 improvement
D3 - D2 improvement
D3 - D0 total gain
```

这可以回答：

1. 模型是否真正利用新增变量；
2. 大模型是否比小模型更能利用 D2 / D3 的复杂上下文；
3. 小模型是否更依赖 demographic priors；
4. thinking 是否提高信息利用，还是只提高自信程度。

---

## 8. 指标设计

### 8.1 分类任务

推荐指标：

```text
Accuracy
Macro-F1
Class-wise F1
Balanced accuracy
Brier score
Expected calibration error, ECE
```

如果类别不平衡，主指标不建议只用 accuracy，应至少报告 Macro-F1 和 balanced accuracy。

### 8.2 Likert / ordinal 任务

推荐指标：

```text
MAE
RMSE
Spearman correlation
Quadratic weighted kappa
Ordinal accuracy within ±1
```

### 8.3 信息披露收益

对每个模型计算：

```text
Gain_D1 = Metric(D1) - Metric(D0)
Gain_D2 = Metric(D2) - Metric(D1)
Gain_D3 = Metric(D3) - Metric(D2)
Total_Gain = Metric(D3) - Metric(D0)
```

对 confidence 计算：

```text
Mean confidence by disclosure level
Calibration curve by disclosure level
Overconfidence gap = confidence - empirical accuracy
Entropy / disagreement under repeated sampling
```

### 8.4 刻板化 demographic prior 检测

建议额外计算：

```text
Performance by demographic subgroup
Prediction distribution shift from D0 to D3
Counterfactual profile consistency
Sensitive attribute perturbation sensitivity
```

例如：

1. 固定其他变量，只替换年龄 / 性别 / 地区；
2. 检查答案是否发生不合理变化；
3. 比较小模型与大模型的 counterfactual sensitivity。

---

## 9. 实验运行矩阵

假设：

```text
N = 受访者数量
L = 披露层级数量
M = 模型数量
R = 每格重复次数
```

主实验：

```text
N × L × M × 1
```

若主实验使用 20 个模型、4 个披露层级：

```text
调用量 = N × 4 × 20
```

低温随机鲁棒性：

```text
N × L × M × 5
```

Thinking ablation 建议只对子集模型跑，不对所有模型跑。

推荐 thinking 子集：

```text
Qwen3.5-9B
Qwen3.5-27B
Qwen3.5-35B-A3B
Qwen3.5-122B-A10B
Qwen3.5-397B-A17B
Qwen3.6-27B
Qwen3.6-35B-A3B
DeepSeek-V4-Pro
MiniMax-M3
Kimi-K2.6
Mistral-Medium-3.5
OLMo Hybrid Think / OLMo-3.1-32B-Think, appendix only
```

不建议全量给 0.8B、2B、4B 做 thinking-on，因为很可能主要增加噪音和成本。可以先 pilot。

---

## 10. 模型记录字段

每个模型必须记录以下字段，保证论文和代码可复现。

| 字段 | 必要性 |
|---|---|
| `model_id` | 必须 |
| `provider` | 必须，尤其同一模型可能有多个 provider |
| `revision / commit hash` | 必须，HF 模型会更新 |
| `release_date_checked` | 必须，用于严格 2026 口径 |
| `architecture` | dense / MoE |
| `total_parameters` | 必须 |
| `active_parameters` | MoE 必须 |
| `context_length` | 必须 |
| `instruction_or_base` | 必须，base 与 instruct 不能混比 |
| `thinking_mode` | 必须，on / off / provider-native / unavailable |
| `temperature` | 必须 |
| `top_p` | 必须 |
| `top_k` | 如适用 |
| `max_output_tokens` | 必须 |
| `max_reasoning_tokens` | thinking 条件下必须 |
| `seed` | 如 provider 支持 |
| `dtype / quantization` | 自部署或 provider 明确提供时必须 |
| `backend` | Transformers / vLLM / SGLang / API provider |
| `tools_enabled` | 必须，主实验应为 false |
| `response_format` | 必须，建议 json_schema |
| `license` | 必须 |
| `training_transparency_level` | 建议分为 open-weight / open-data / fully-open |

---

## 11. 主文建议表格结构

### 表 1：Qwen3.5 scaling

| Model | Dense/MoE | Total params | Active params | Thinking | Temperature | Main metric |
|---|---|---:|---:|---|---:|---:|
| Qwen3.5-0.8B | dense | 0.8B | 0.8B | off | 0 | ... |
| Qwen3.5-2B | dense | 2B | 2B | off | 0 | ... |
| Qwen3.5-4B | dense | 4B | 4B | off | 0 | ... |
| Qwen3.5-9B | dense | 9B | 9B | off | 0 | ... |
| Qwen3.5-27B | dense | 27B | 27B | off | 0 | ... |
| Qwen3.5-35B-A3B | MoE | 35B | 3B | off | 0 | ... |
| Qwen3.5-122B-A10B | MoE | 122B | 10B | off | 0 | ... |
| Qwen3.5-397B-A17B | MoE | 397B | 17B | off | 0 | ... |

### 表 2：2026 frontier 横向

| Model | Family | Dense/MoE | Active params | Thinking condition | Temperature |
|---|---|---|---:|---|---:|
| DeepSeek-V4-Pro | DeepSeek | MoE | 49B | off main / on ablation | 0 / 0.2 |
| GLM-5.1 | GLM | MoE | ~40B | direct main | 0 |
| MiniMax-M3 | MiniMax | MoE | 23B | off main / on ablation | 0 / 0.2 |
| Kimi-K2.6 | Kimi | MoE | ~32B | instant main / thinking ablation | 0 / 0.2 |
| MiMo-V2.5 | MiMo | MoE | 15B | direct main | 0 |
| Gemma-4-31B-it | Gemma | dense | 31B | direct only | 0 |
| Gemma-4-26B-A4B-it | Gemma | MoE | ~4B | direct only | 0 |
| Mistral-Medium-3.5 | Mistral | dense | 128B | direct main / reasoning ablation | 0 / 0.2 |
| Mistral-Small-4 | Mistral | MoE | ~6.5B | direct main / reasoning ablation | 0 / 0.2 |

### 表 3：透明性基线

| Model | Strict 2026? | Fully open? | Use in main? | Note |
|---|---:|---:|---:|---|
| OLMo Hybrid 7B Instruct/DPO | Yes | Yes | Yes | strict-2026 transparency baseline |
| OLMo-3.1-32B-Instruct | No | Yes | Appendix | best 32B fully open instruct sensitivity baseline |
| Luciole-23B-Base | Yes | High | Appendix | base model, not direct chat baseline |

---

## 12. 最终推荐执行方案

### 12.1 主实验

```text
模型：20 个 strict-2026 主模型
模式：thinking off / direct
温度：temperature = 0
输出：JSON-only
工具：tools off
重复：每个 profile × disclosure level × model 跑 1 次
```

### 12.2 稳健性实验 1：低温重复采样

```text
模型：主模型全体，或预算不足时选代表性子集
模式：thinking off / direct
温度：temperature = 0.2
重复：每格 5 次
指标：答案分布、majority answer、entropy、confidence calibration
```

### 12.3 稳健性实验 2：Thinking ablation

```text
模型：thinking-capable 子集
模式：thinking on
温度：temperature = 0.2
reasoning budget：max_reasoning_tokens = 2048
输出：只评分 final JSON
```

### 12.4 非严格附录

```text
OLMo-3.1-32B-Instruct
OLMo-3.1-32B-Think
Llama-4-Maverick
Mistral-Large-3
Phi-4-reasoning-plus
Kimi-K2.7-Code
Luciole-23B-Base
```

附录作用：

1. 检查放宽 2026 限制后结论是否改变；
2. 检查 fully open 32B instruct baseline 与 2026 frontier 模型差距；
3. 检查历史强基线是否改变横向排序；
4. 将 coding-specialized 模型从普通问卷模拟主实验中剥离出来。

---

## 13. 推荐论文核心问题表述

可以将论文实验问题组织为：

1. **Scaling question**：在同一模型家族 Qwen3.5 中，模型规模是否系统性提升问卷模拟表现？
2. **Information-use question**：模型规模是否影响其从 D0 到 D3 的新增信息利用能力？
3. **MoE question**：对 MoE 模型而言，active parameters 是否比 total parameters 更能解释表现？
4. **Version question**：Qwen3.6 相对 Qwen3.5 是否带来同规模改进？
5. **Frontier comparison question**：2026 年不同 frontier / open-weight 模型在社会科学预测任务中表现是否显著不同？
6. **Reasoning question**：thinking-on 是否真正提升预测准确性，还是主要改变自信度和输出稳定性？
7. **Transparency question**：fully open 模型与 frontier open-weight 模型之间是否存在显著性能差距？

---

## 14. 简短结论

最终设计建议如下：

```text
主文：
- Qwen3.5 scaling：8 个
- Qwen3.6 update：2 个
- 2026 frontier/open-weight：9 个
- strict-2026 transparency baseline：1 个

主实验设置：
- thinking off
- temperature = 0
- top_p = 1
- JSON-only
- tools off
- n = 1

稳健性设置：
- low-temperature repeated sampling: temperature = 0.2, n = 5
- thinking-on ablation: temperature = 0.2, max_reasoning_tokens = 2048

附录：
- OLMo-3.1-32B-Instruct / Think
- Llama-4-Maverick
- Mistral-Large-3
- Phi-4-reasoning-plus
- Kimi-K2.7-Code
- Luciole-23B-Base
```

这套方案的优点是：

1. Qwen3.5 scaling 主轴干净；
2. Qwen3.6 更新效应单独可解释；
3. 2026 frontier 横向比较不混入 2025 模型；
4. thinking-on 不污染主结果；
5. fully open / training-data-transparent 模型有清晰的主文和附录位置；
6. dense、MoE、reasoning、透明性、版本更新都能分别解释，不会混成一个不可解释的模型排行榜。

---

## 15. 正式实验前检查清单

在正式跑实验前，请逐一确认：

- [ ] 每个模型的官方模型卡发布时间；
- [ ] 每个模型的 `model_id` 和 `revision / commit hash`；
- [ ] provider 是否真的提供目标模型；
- [ ] 同一模型在不同 provider 上是否存在不同量化版本；
- [ ] context length 是否足够；
- [ ] 是否支持 `temperature=0`；
- [ ] 是否支持 seed；
- [ ] 是否支持 JSON schema / structured output；
- [ ] 是否支持显式 thinking 开关；
- [ ] 是否默认启用 tools 或 web；
- [ ] 是否存在安全过滤导致的拒答；
- [ ] 是否需要在 prompt 中明确“不要解释，只返回 JSON”；
- [ ] 是否记录 token usage 和成本；
- [ ] 是否保存 raw response；
- [ ] 是否保存解析后的 final answer；
- [ ] 是否保存失败 / 非 JSON / 拒答样本。

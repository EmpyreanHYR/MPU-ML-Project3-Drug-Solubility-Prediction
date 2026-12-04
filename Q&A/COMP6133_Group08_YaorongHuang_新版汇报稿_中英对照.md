# Huang Yaorong · 新版汇报稿（中英对照）

COMP6133 Group 08 · P2622902 · 2026-12-04

**对应版本**：当前 26 页 HTML 汇报的第 **12–20 页**。本文重新编写，不沿用旧稿的页码、字数或时间安排。

**使用方式**：正式英文汇报只朗读 English；中文用于理解与中文排练。两种语言表达同一组事实，不在现场逐句重复两遍。详细推导、全部图表读法与追问见配套《逐页要素详解与答辩》。

**排练长度**：英文正文约 900 词；数字完整读出并加入停顿后，可先按约 8–10 分钟排练，再以个人录音计时为准。此长度未沿用旧稿或整组 15 分钟版本的分配。

**分工边界**：接续 Chunsheng 的 SOLAR-H，只讲本方法的表示、学习器、选权与证据；不重讲 Jiayun 的数据清洗和共同划分，不展开温度因果分析，也不提前演示 Haoyang 的 Web UI。

**讲述主线**：构造分子对表示 → 平衡训练影响 → 两分支预测 → 内层选权 → 外层结果 → 权重与随机性 → 树归因 → 两个融合算例。

## 第 12 页 · Method 2 · ExtraTrees–TabPFN

**这一页要让听众明白 / Takeaway**：我的部分回答如何构建、选择和解释这个融合方法。

### 中文主讲

我是黄耀荣。接下来介绍第二条建模路线：ExtraTrees 与 TabPFN 的异构融合。我的部分主要回答三个问题：怎样表示药物与溶剂这一分子对，怎样让不同母体在训练中得到合理的关注，以及怎样结合两个模型的预测。随后，我会用相同评估协议下的实验结果、敏感性分析和预测解释，说明这套方法带来了什么改善，以及哪些结论仍有边界。

### English

I am Yaorong Huang. I will introduce our second modelling route: a blend of ExtraTrees and TabPFN. My part answers three questions: how we represent a drug–solvent pair, how we balance the influence of different drug parents, and how we combine two prediction models. I will then examine the results, sensitivity checks and prediction explanations, including the limits of the evidence.

## 第 13 页 · Interactions, parent weighting and heterogeneous fusion

**这一页要让听众明白 / Takeaway**：表示、训练权重与预测融合分别解决不同问题。

### 中文主讲

这个方法有三个组成部分。首先，树分支的交互表示将药物描述符、溶剂描述符和温度，与对应描述符的乘积、绝对差拼接起来。每个分子有 217 个描述符，因此共构造 869 列。乘积和差值为树提供直接描述分子对匹配关系的坐标。

其次，我们将母体记录数的倒数作为候选训练权重。指数为一时，每个母体的总权重相等，可以减轻记录多的母体对训练的主导。最后，我们对两个分支的预测做凸组合，权重由内层折外预测选择。图中的 75% ExtraTrees 和 25% TabPFN 是完整开发集选出的部署比例；外层验证中会在各折内部重新选参。

### English

The method has three components. First, the tree's interaction representation combines drug descriptors, solvent descriptors and temperature with descriptor products and absolute differences. With 217 descriptors per molecule, this gives 869 columns. Products and differences expose pair matching directly to the tree.

Second, inverse parent-count weighting is a candidate training choice. An exponent of one gives every parent equal total weight, reducing the dominance of heavily sampled parents. Third, we form a convex blend, using inner out-of-fold predictions to choose its weight. The displayed seventy-five–twenty-five ratio is the full-development deployment choice. Outer validation repeats selection within each fold.

## 第 14 页 · Two branches learn from different representations

**这一页要让听众明白 / Takeaway**：两个分支接收不同的表格表示，学习方式也不同。

### 中文主讲

两个分支接收相同的原始条件，预测相同的对数溶解度，但使用不同的表示和学习方式。部署的 ExtraTrees 分支从 869 列开始，只在训练数据中拟合缺失值插补和零方差过滤，再训练随机化的回归树。每棵树给出一个预测，最后取平均。

TabPFN 分支采用预训练的表格模型，根据带标签的训练样本作为上下文，对新样本进行推断。本项目没有对它进行梯度微调。完整开发集选出的部署表示只有 23 列，也就是两侧各 11 个基础描述符加温度。母体样本权重直接用于树分支，TabPFN 适配器不支持这种权重；但模型选择和融合评价仍使用母体等权 MAE。这里展示的是部署配置，不能把它当成每个外层折的固定配置。

### English

Both branches receive the same raw conditions and predict log solubility, but their representations and learning procedures differ. The deployed ExtraTrees branch starts with 869 columns. Median imputation and zero-variance filtering are fitted on training data only. The model then averages predictions from randomised regression trees.

TabPFN uses a pretrained tabular model, conditioning on labelled training examples to predict a new query. We perform no gradient fine-tuning. Its selected deployment representation has 23 columns: eleven basic descriptors for each molecule, plus temperature. Sample weights directly affect the tree branch; the TabPFN adapter does not support them. Selection and blending still use parent-equal MAE. These are deployment choices, rather than fixed configurations for every outer fold.

## 第 15 页 · Choose the blend on inner predictions, then refit

**这一页要让听众明白 / Takeaway**：选权使用内层预测，外层结果用于评估。

### 中文主讲

融合权重通过三个步骤确定。首先，在当前外层训练集内部进行分组交叉验证，让每条内层验证记录都得到两个没有见过它所属母体的模型预测，并按记录对齐。其次，在零、四分之一、二分之一、四分之三和一这五个候选值中选择 TabPFN 的权重，目标是最小化母体等权 MAE。

最后，用选出的参数重新拟合两个分支，冻结融合权重，再预测外层验证母体。部署时，在完整开发集上重复选择与拟合，得到这里的 0.75 和 0.25。这样，外层预测结果不会被拿来反向选择本折权重。需要说明的是，这仍属于多轮开发后的探索性比较，嵌套验证并不能消除全部研究过程中的选择偏差。

### English

Weight selection has three steps. First, grouped validation within the current outer training set gives each inner validation record two predictions from models that did not see its parent. These predictions are aligned by record. Second, we test five TabPFN weights: zero, one quarter, one half, three quarters and one. We minimise parent-equal MAE.

Finally, we refit both branches, freeze the weight and predict the outer validation parents. Deployment repeats selection and fitting on the full development set, producing the displayed weights. Outer outcomes do not select their own fold's weight. However, this remains an exploratory comparison after several development rounds; nested validation does not remove all research-level selection bias.

## 第 16 页 · Feature enhancement and fusion lower parent error

**这一页要让听众明白 / Takeaway**：先看总提升，再区分强单模上的增量与统计证据。

### 中文主讲

现在看相同外层评估口径下的三个阶段。基础 ExtraTrees 的母体等权 MAE 为 0.7469，允许在内层选择丰富表示和训练权重的树方案为 0.6831，融合方案进一步达到 0.6668。第一阶段相对基础树降低了 8.54%；融合相对丰富树再降低约 2.39%。

这里的 0.6831 评价的是折内自适应选择流程，并不是固定 869 维加固定母体等权的单一配置。融合相对基础树的配对差值为负 0.0801，95% 区间完全在零以下。但相对丰富树或 TabPFN 单支，区间仍跨零。因此，结果支持相对基础树的改善；对于强单分支，我只声称更好的点估计。

### English

We now compare three stages under the same outer evaluation. Parent-equal MAE is 0.7469 for basic ExtraTrees, 0.6831 for the tree procedure that selects rich representations and training weights internally, and 0.6668 for the blend. The tree-stage reduction is 8.54%; blending gives about another 2.39% relative to that tree procedure.

The 0.6831 score evaluates adaptive selection, not one fixed, weighted 869-feature configuration. Against the basic tree, the blend's paired difference is minus 0.0801, with a ninety-five-percent interval entirely below zero. Intervals against either strong single branch cross zero. The blend therefore improves on the basic tree in this analysis, while its advantage over the strong branches remains a point-estimate finding.

## 第 17 页 · The blend leads the four reported metrics

**这一页要让听众明白 / Takeaway**：四项指标一致，但归一化分数不等于预测准确率。

### 中文主讲

雷达图将五个代表性模型放在一起比较。三个误差轴已反转，所有轴按报告中十三种方案的范围归一化，所以越靠外越好。这里的 1 只表示这一组比较中的最优数值，不表示预测完全正确。

融合方案的四项点估计均最优：母体等权 MAE 为 0.6668，逐行 MAE 为 0.6510，RMSE 为 0.8842，R 平方为 0.5234。相对基础树，母体等权 MAE 总共降低 10.73%。这些是开发集嵌套交叉验证的探索结果；独立保留测试集尚未用于确认这项改善。四项指标也不是四次独立的显著性检验。

### English

The radar compares five representative models. The three error axes are reversed, and all axes are normalised using the range across thirteen reported methods, so farther out is better. A score of one means the best value within this comparison, not perfect prediction.

The blend has the best point estimates on all four metrics: parent-equal MAE of 0.6668, row MAE of 0.6510, RMSE of 0.8842, and R squared of 0.5234. Its total parent-MAE reduction against the basic tree is 10.73%. These are exploratory development nested-validation results. The independent holdout has not confirmed this improvement, and the four metrics are not four independent significance tests.

## 第 18 页 · Blend gains persist across tested weights and seeds

**这一页要让听众明白 / Takeaway**：固定权重扫描、自适应选权与部署权重是三种不同口径。

### 中文主讲

左图让所有外层折使用同一个固定权重。两个端点分别是单独的树和单独的 TabPFN，中间三个融合点的误差都更低。五个固定点中，二分之一的误差最低，但它不能用于反向选择部署权重；那会把外层评估结果用于调参。虚线的 0.6668 则来自各折在内层分别选权的流程。

右侧展示三次训练随机种子的结果，母体等权 MAE 从 0.6635 到 0.6690，极差约为 0.0056。这说明在固定分组划分与既定选参流程下，对这三种训练随机性的变化较小。五个外层折的 TabPFN 权重分别为 0.25、0.25、零、0.25 和 0.5，也说明 0.25 不是普遍最优常数。

### English

The left curve applies one fixed weight across all outer folds. Its endpoints are the tree alone and TabPFN alone; all three intermediate blends have lower error. One half is best among these five fixed points, but using that outer result to choose deployment would tune on the evaluation data. The dashed 0.6668 result instead comes from selecting weights separately inside each fold.

On the right, three training seeds produce parent-equal MAE between 0.6635 and 0.6690, a range of about 0.0056. This indicates limited variation for these seeds under the fixed grouped split and selection procedure. Fold weights are 0.25, 0.25, zero, 0.25 and 0.5. The deployment weight is therefore not a universal optimum.

## 第 19 页 · Drug structure and pair interactions dominate TreeSHAP

**这一页要让听众明白 / Takeaway**：归因解释部署树的预测依赖，不是整个融合模型的因果分解。

### 中文主讲

这里用 TreeSHAP 解释部署的树分支。解释样本有 227 条，覆盖全部 128 个开发母体。部署树从 869 个候选输入列中经过训练数据上的零方差过滤，保留 665 列；这些列不等于经过重要性排序选出的最优特征。

我们把 SHAP 值按特征功能分组，计算母体等权的平均绝对净归因。药物描述符约为 0.4660，交互特征约为 0.4324，均高于溶剂描述符和温度组。这说明在这个已拟合的树模型与解释样本中，药物结构和交互表示占据主要归因。条长的单位是对数溶解度，不是百分比；这也不证明因果效应，或解释了 TabPFN 分支。

### English

TreeSHAP explains the deployed tree branch using 227 records covering all 128 development parents. Training-data zero-variance filtering leaves 665 of the original 869 columns. This is not a ranking of the best 665 features.

We group SHAP values and calculate parent-equal mean absolute net attributions. Drug descriptors contribute about 0.4660 and interaction features about 0.4324, larger than the solvent and temperature groups. These groups therefore dominate attribution for this fitted tree and explanation sample. The units are log solubility, not percentages. These values neither establish causal effects nor explain the TabPFN branch.

## 第 20 页 · TabPFN adjusts the tree prediction in both directions

**这一页要让听众明白 / Takeaway**：固定融合权重也能产生方向不同的样本修正，但算例不替代独立验证。

### 中文主讲

最后，用两个丙酮中的开发集案例展示融合的计算方式。修正量等于四分之一乘以 TabPFN 预测减去树预测。对于 13.2 摄氏度的赤藓糖醇，TabPFN 给出更低的预测，融合相对树向下调整 0.0553 个对数单位。对于 70.2 摄氏度的 Dane 盐，TabPFN 给出更高的预测，融合向上调整 0.0199。

两个案例都使融合预测比树预测更接近实测值，但融合并没有优于各自的 TabPFN 预测。因此，这一页说明固定权重如何产生双向修正，不能证明逐样本总能纠错。它们也是部署模型在开发数据上的拟合案例，泛化比较仍应看前面的折外结果。下面请 Haoyang 介绍系统部署与演示。

### English

Finally, two development examples in acetone illustrate the blend arithmetic. The correction equals one quarter of the TabPFN prediction minus the tree prediction. For erythritol at 13.2 degrees Celsius, TabPFN predicts lower, moving the blend down by 0.0553 log units. For the Dane salt at 70.2 degrees, TabPFN predicts higher, moving it up by 0.0199.

Both blended predictions are closer to the observations than the tree predictions, but neither beats its corresponding TabPFN prediction. These cases explain bidirectional adjustment with fixed weights; they do not show that blending always corrects an error. They are fitted development examples. Generalisation comparisons come from the earlier out-of-fold results. Haoyang will now introduce deployment and the system demonstration.

## 排练时的数字与读法

| 写法 | English reading | 中文理解 |
|---|---|---|
| ExtraTrees | extra trees | 极端随机树集成 |
| TabPFN | tab P F N | 表格先验拟合网络 |
| α | alpha | 本稿始终指 TabPFN 的融合权重 |
| OOF | out-of-fold | 折外；不是训练集内拟合预测 |
| MAE | M A E / mean absolute error | 平均绝对误差 |
| RMSE | R M S E | 均方根误差 |
| R² | R squared | 决定系数 |
| 0.6668 | zero point six six six eight | 主表母体等权 MAE |
| −0.0801 | minus zero point zero eight zero one | 融合减基础树的配对差值 |
| 95% CI | ninety-five-percent confidence interval | 95% 置信区间 |
| log₁₀ S | log base ten of solubility | 十进制对数摩尔溶解度 |

本稿的数字、配置与范围已对照当前幻灯片、部署配置、各折选参记录及冻结实验结果。算法术语参考 [ExtraTrees 官方文档](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesRegressor.html)、[TabPFN 原论文](https://www.nature.com/articles/s41586-024-08328-6)；项目特定结论以配套手册的本地证据索引为准。

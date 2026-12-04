# Huang Yaorong · 逐页要素详解与答辩（中英对照）

COMP6133 Group 08 · P2622902 · 2026-12-04

对应当前 26 页汇报的第 **12–20 页**。每节依照页面上的阅读顺序解释标题、文字、公式、坐标、图例、数值与结论边界。先用配套《新版汇报稿》排练，再用本手册准备追问。这里的长答案用于理解，不要求在主讲时全部读出。

This handbook follows slides 12–20 of the current 26-slide deck. It explains each substantive slide element and supplies bilingual answers to likely questions. The long explanations are preparation material, rather than additional spoken slide text.

## 使用前先分清四种证据

| 层级 / Level | 中文解释 | English explanation |
|---|---|---|
| 部署配置 / Deployment configuration | 完整开发集选参后拟合的具体模型：树 869 列起步、过滤后 665 列；TabPFN 选中 23 列；融合 0.75/0.25。用于解释部署模型怎样计算。 | A concrete fit selected on the full development set: 869 initial tree columns, 665 retained; 23 TabPFN columns; a 0.75/0.25 blend. It describes deployment arithmetic. |
| 外层验证流程 / Outer-validation procedure | 各外层折仅在自身训练母体中选表示、参数和权重，再预测该折未见母体。主表 0.6831、0.6827、0.6668 对应这种流程，不固定为部署配置。 | Each outer fold selects representations, parameters and weights within its own training parents, then predicts unseen parents. Main-table scores evaluate this procedure, not a fixed deployment configuration. |
| 固定权重扫描 / Fixed-weight scan | 使用同一套折外分支预测，让所有折共享一个给定 α；这是敏感性比较，不能拿它的外层最低点反选部署权重。 | A sensitivity comparison that applies a common α to out-of-fold branch predictions. Its best outer result cannot select the deployment weight. |
| 拟合案例与归因 / Fitted cases and attribution | 解释开发数据上的部署模型行为；不等于外层验证，更不等于独立保留测试。 | Describes a deployed fit on development examples. It is neither outer validation nor independent holdout evaluation. |

**统一结论范围**：本方法属于多轮开发后的探索性研究。共同协议包含 128 个开发母体、1507 行；33 个独立保留母体、397 行未用于本轮确认性评估。外层折中“未见母体”不等于这 33 个独立保留母体。

**Scope**: this is exploratory work after multiple development rounds. The common protocol uses 128 development parents and 1,507 rows; the separate 33-parent, 397-row holdout has not confirmed these results. Unseen parents in outer folds are not the independent holdout parents.

## 所有页面共有的要素

| 要素 / Element | 中文解释 | English explanation |
|---|---|---|
| 顶部 SOLAR、课程名与导航 | 项目标识与翻页工具，不属于算法结构。Web UI 链接用于系统演示，由 Haoyang 展开；本部分不需要切换到应用。 | Project identity and navigation, rather than model components. Haoyang owns the application demonstration; this section can remain in the deck. |
| Unit 03 与页面小标题 | 表示第三个成员工作单元及本页任务。03 不是第三个模型或第三折。 | Identifies the third work unit and the page's role. It does not mean a third model or fold. |
| Presenter 与 P2622902 | 主讲人与学号，不是模型版本号、随机种子或实验编号。 | Presenter identity and student number, not a model version, seed or experiment ID. |
| 底部来源链接 | 指向报告相关页；报告页码与幻灯片页码不同。方法新增页还依据源码与部署元数据。来源不是一条新的实验结论。 | Points to the relevant report page; report and slide numbers differ. Added method pages also use code and deployment metadata. |
| 页码、进度条、Previous / Next | 当前全套共 26 页；Huang 负责 12–20。调整浏览器比例不会改变算法和数值。 | The deck contains 26 slides; Huang presents 12–20. Browser scaling does not change model results. |

## 第 12 页 · Method 2 · ExtraTrees–TabPFN

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| Method 2 | 第二条建模路线，与 Chunsheng 的 SOLAR-H 并列。不是“把 SOLAR-H 的输出再送入 TabPFN”，两者是不同方案。 | A second modelling route alongside SOLAR-H. It does not feed SOLAR-H predictions into TabPFN. |
| ExtraTrees–TabPFN | 两个异质预测分支的加权集成。树集成本身已有多棵树，再与一个表格预训练模型分支融合。连字符不代表同一种新神经网络架构。 | A weighted ensemble of two different prediction branches. ExtraTrees already contains many trees; its output is blended with a pretrained tabular branch. |
| Pair features | 一条记录同时描述药物、溶剂和温度。模型需要表示“这个药物在这个溶剂及条件下”的关系。不是只看药物名字。 | Each row describes a drug, solvent and temperature, so the representation must capture a conditional molecular pair rather than a drug name alone. |
| Parent weighting | 用候选训练权重调节同一母体不同记录的影响。母体是共同协议中的药物分组，既不等于一行，也不等于一个药物–溶剂配对。 | Candidate training weights adjust the influence of records from the same drug parent. A parent is a drug group, not a row or a drug–solvent pair. |
| Fusion and experimental evidence | 本部分同时讲方法与验证：如何组合、怎样选权、点估计与不确定性怎样读。不能只讲“两个模型平均效果好”。 | Covers both construction and evidence: combining predictions, selecting weights, interpreting point estimates and uncertainty. |
| How does each change affect unseen-parent prediction? | 后面的阶段比较回答总体改进；局部 pilot 才能更有针对性地讨论单个设计。主表阶段差异不能自动证明每个组件独立贡献。 | Stage comparisons assess overall progress. Targeted pilots address individual design choices; main-table differences do not isolate every component. |

### 可能提问与双语回答

**12-1 你的工作与其他成员有什么区别？ / How is your part different from the others?**

中文：我的部分把原始分子条件变成两种表格表示，构建树与 TabPFN 的分支，并用内层折外预测选择融合权重，再分析效果与模型依赖。数据与共同验证协议由 Jiayun 介绍，SOLAR-H 由 Chunsheng 介绍，系统接口由 Haoyang 介绍。

English: I develop the two representations and prediction branches, select blend weights from inner out-of-fold predictions, and examine performance and model dependence. Jiayun introduces data and the shared protocol, Chunsheng covers SOLAR-H, and Haoyang covers the application.

**12-2 你提出了新的 ExtraTrees 或 TabPFN 算法吗？ / Did you invent a new ExtraTrees or TabPFN algorithm?**

中文：没有。我们使用已有学习器，项目工作是面向本任务的表示设计、母体层级训练与选参、融合和评估。不能把公开预训练模型称为我们从零训练的基础模型。

English: No. We use established learners. Our project work concerns task-specific representations, parent-level training and selection, blending, and evaluation. The public pretrained foundation model was not trained from scratch by us.

## 第 13 页 · Interactions, parent weighting and heterogeneous fusion

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| 01 Rich pair features | 表示层的设计。与后两行的“训练记录怎么加权”和“预测怎么组合”属于不同层次，三种权重或表示概念不要混用。 | Representation design, distinct from weighting training records and combining predictions in the next two rows. |
| D、S、T | D 是药物描述符向量，S 是溶剂描述符向量，T 是温度标量。这里 S 在公式中表示 solvent vector；目标中的溶解度也常写 S，要根据上下文区分。 | D is the drug descriptor vector, S the solvent vector, and T scalar temperature. S here means solvent features; in log-solubility notation it can instead denote solubility. |
| 分号与 R⁸⁶⁹ | 分号表示向量拼接，R⁸⁶⁹ 表示 869 维实数输入空间。不是矩阵乘法，也不是 869 条数据。 | Semicolons mean concatenation; R⁸⁶⁹ is a real-valued feature space with 869 columns, not 869 records. |
| D ⊙ S | Hadamard 逐元素乘积：第 j 项为 DⱼSⱼ，得到 217 项。不是对所有药物描述符与所有溶剂描述符做 217² 个交叉。它把对应性质的联合大小写成可分裂的坐标。 | Elementwise products DⱼSⱼ yield 217 columns, not all 217² cross-products. They expose joint values of corresponding properties as individual split coordinates. |
| 绝对差 abs(D − S) | 第 j 项为 abs(Dⱼ − Sⱼ)，得到 217 项，提供对应性质的差异大小。绝对值消去方向，但原始 D、S 块仍保留两侧身份；不能说整个表示因此对称。 | The 217 absolute differences encode mismatch magnitudes. They discard difference direction, but the original D and S blocks still preserve the two sides' identities. |
| 217 与 869 | 当前描述符集合每侧 217 列；217 + 217 + 1 + 217 + 217 = 869。217 是本项目环境的 RDKit 描述符数，不是所有版本永远相同的常数。 | The project environment supplies 217 descriptors per molecule. Four blocks of 217 plus temperature give 869. Descriptor counts can vary with software versions. |
| 产品、差值的物理含义 | 提供尺寸、极性等对应性质的匹配代理，不是直接测量溶剂化自由能、氢键能或晶格能。是否有预测价值仍需实验验证。当前 RichTree 主分支生成原始描述符乘积与绝对差，不能套用另一套归一化模型的实现来解释它。 | Matching proxies for properties such as size and polarity, not measured interaction energies. Predictive usefulness requires evidence. The main RichTree implementation uses raw descriptor products and differences. |
| 02 wᵢ ∝ n(gᵢ)⁻ᑫ | i 是训练记录；gᵢ 是其母体；n(gᵢ) 是当前训练子集中该母体的记录数；q 是权重指数。∝ 允许统一归一化，不改变相对权重。 | i indexes a training row, gᵢ its parent, n(gᵢ) its count in the current training subset, and q the exponent. Proportionality allows a shared normalisation factor. |
| q = 1 与母体等权 | 同一母体的总权重为 n × 1/n = 1。教学例：100 行母体每行 0.01，2 行母体每行 0.5，两组总和都为 1。这是原理示例，不是本项目某两个药物的实测计数。 | At q = 1, each parent totals n × 1/n = 1. Illustratively, 100 rows weighted 0.01 and two rows weighted 0.5 each give equal parent totals. These are teaching counts. |
| 训练中的权重 | 对树而言，权重影响加权分裂评价和叶节点预测，不只是算指标时再修正。树默认平方误差准则；按母体等权评价 MAE 不等于树直接最小化 MAE。 | Weights affect tree split criteria and leaf predictions, not merely evaluation. The tree uses the default squared-error criterion; parent-equal MAE selection is a separate objective. |
| 03 Convex blend | yhat(x) = (1 − α) fET(x) + α fPFN(x)，0 ≤ α ≤ 1。f 是两个分支的预测函数；α 始终是 TabPFN 权重。两项非负、和为 1，预测位于两支之间。 | The two prediction functions are combined with nonnegative weights summing to one. Alpha is always the TabPFN weight, and the blend lies between the two branch outputs. |
| x 与两种输入 | x 代表同一原始药物–溶剂–温度条件。两个函数可以在内部使用不同特征映射，并不要求输入矩阵列数相同。 | x denotes the same raw query; the two functions may internally use different feature mappings and column counts. |
| 75% / 25% | 部署预测贡献的线性系数，不是样本比例、训练轮次、预测准确率或特征重要性。也不意味着 TabPFN 只参与四分之一记录。 | Prediction coefficients, not sample fractions, training allocation, accuracy or feature importance. Both branches predict every query. |

### 可能提问与双语回答

**13-1 树自己能学交互，为什么还显式构造？ / Why construct interactions if trees can learn them?**

中文：树能通过多次轴向切分近似交互。显式乘积和差值使某些配对关系成为单个输入方向，可能用更少切分表达。但这是一种归纳偏置，不保证普遍有效，也不能代替对照实验。

English: Trees can approximate interactions through multiple axis-aligned splits. Explicit products and differences can expose some pair relations in one coordinate. This is an inductive bias with possible benefits, not a universal guarantee.

**13-2 为什么不用重采样？ / Why use weights rather than resampling?**

中文：树原生接受样本权重，可以调节母体影响而不复制或丢弃记录。不过小母体的噪声也可能被放大，因此 q 要作为内层候选，不应断言 q = 1 在每个折都最好。

English: Native sample weights adjust parent influence without duplicating or discarding records. They can also amplify noise in small groups, so the exponent is selected internally rather than assumed optimal in every fold.

**13-3 特征数比母体数多，是否必然过拟合？ / Do more features than parents necessarily cause overfitting?**

中文：这提高了风险，但不直接决定结果。我们通过树随机化、叶节点限制、训练内预处理和母体分组验证控制与观察风险。不能把 1507 行当作 1507 个独立药物，也不能仅凭维度就宣称安全。

English: It increases risk but does not determine the outcome. Randomisation, leaf constraints, training-only preprocessing and grouped validation help control and assess it. The 1,507 rows are not independent drug parents.

**13-4 两种“权重”有什么不同？ / How do the two kinds of weights differ?**

中文：wᵢ 调整训练记录的影响，α 调整训练后两个模型预测的贡献。一个作用于样本，一个作用于模型输出；TabPFN 不支持样本权重，不妨碍用母体等权指标选择它及其融合权重。

English: Row weights adjust training-example influence; alpha adjusts the contribution of fitted prediction functions. Unsupported TabPFN sample weights do not prevent parent-equal model and blend selection.

## 第 14 页 · Two branches learn from different representations

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| Drug SMILES、solvent SMILES | SMILES 是编码分子连接结构的字符串；经 RDKit 转成描述符后进入本项目模型，不是把字符直接交给语言模型。SMILES 能表示的结构不等于完整固态信息。 | SMILES encodes molecular connectivity. RDKit descriptors, rather than raw language tokens, enter these models; full solid-state information is absent. |
| Temperature 与 log₁₀ solubility | 输入温度沿用项目数据的摄氏度数值口径；输出为摩尔溶解度的十进制对数。y = −3 表示 10⁻³ mol/L。不是二分类“可溶/不可溶”。 | Temperature follows the project's Celsius-scale values. The regression target is log-base-ten molar solubility; −3 corresponds to 10⁻³ mol/L. |
| 左右两个分支 | 原始条件相同，输出单位相同，但特征映射和学习器不同。异构包含学习机制差异，也包含当前部署表示的差异。 | The branches share raw conditions and output units but differ in representation and learning mechanism. |
| ExtraTrees 的 869 列 | 此页明确讲完整开发集选出的部署配置。构造后只删除零方差列，保留列仍分为药物、溶剂、温度和交互。各外层折不是都用这 869 列。 | This is the full-development deployment configuration, not a fixed choice across outer folds. Retained columns still belong to the four functional blocks. |
| Training-only median imputation | 训练集内每列的中位数用于填补无法计算等非有限描述符。验证和查询只使用已经拟合的填补规则，不能先在全数据上估计再做交叉验证。 | Per-column medians are learned on training data. Validation and query rows use that fitted transform; global fitting before cross-validation would leak information. |
| Zero-variance filtering | 删除当前训练数据上恒定的列。这不等于相关性筛选、重要性筛选、PCA，也不能说 665 列就是“最优特征”。 | Drops columns constant in the training data. It is not correlation filtering, feature-importance selection or PCA. |
| Parent-balanced fitting | 部署 q = 1；真实外层流程在候选 q 中选择。少记录母体影响增大，但不改变数据标签，也不意味着每棵树抽相同数目的每个母体。 | Deployment uses q = 1; outer selection considers candidates. Weights change influence, not labels or per-parent sample counts in each tree. |
| Random feature subsets | 每个节点考虑随机子集中的特征，降低树之间的相似性。部署 max_features = 0.7，不表示永久只保留 70% 输入。 | Each split considers a random feature subset. Deployment max_features = 0.7 is a per-split choice, not permanent removal of 30% of columns. |
| Random split thresholds | 对候选特征生成随机阈值，再依据分裂准则比较候选切分。不是树完全不看 y 随便切，也不是像常规最优切分那样穷举所有阈值。 | Candidate thresholds are random, but the split criterion still compares candidates using targets. Random thresholds do not mean target-free splitting. |
| Average randomised trees | 部署有 300 棵树；每棵树产生叶节点预测再平均。这里 iterations 在封装中映射到 n_estimators，不是 boosting 的 300 次残差迭代。 | Deployment averages 300 regression trees. The wrapper's iterations parameter maps to the number of trees, not boosting rounds. |
| TabPFN v2 | Tabular Prior-data Fitted Network 的 v2 公共 checkpoint。项目利用其已有预训练能力，并没有在本项目数据上从零训练 Transformer。 | Uses the public v2 checkpoint of a Tabular Prior-data Fitted Network, rather than a Transformer trained from scratch in this project. |
| 23 列与 small | 11 药物基础描述符 + 11 溶剂基础描述符 + 1 温度；这是完整开发集选中的 small 配置。外层各折实际选中了 full，约 435 列；不能说主表所有 TabPFN 预测都来自 23 列。 | Deployment selects small: 11 descriptors per molecule plus temperature. The outer folds selected full, about 435 columns; their scores are not from fixed 23-column fits. |
| Labelled training rows as context | 推断利用当前训练行的 X 和 y，并接收查询 X；查询的未知 y 不作为上下文。fit 保存/准备上下文，predict 执行模型推断。 | Uses labelled training rows and an unlabelled query. The query target is absent. Fit prepares context; predict performs inference. |
| No gradient fine-tuning | 本项目未用梯度更新 checkpoint 参数，但仍要选择表示、准备上下文并执行计算。不能说“没使用训练标签”“完全没训练成本”或“永不允许微调”。 | This project does not update checkpoint parameters by gradients, but still selects representations and computes context-based predictions. It does use training labels. |
| No sample-weight argument | 指本项目 v2 适配器没有把 wᵢ 送进原生 TabPFN 推断；不扩大为所有未来版本都不支持，也不等于本项目做了上下文重采样。 | Describes this v2 adapter, not every future version. No sample weights are passed into TabPFN, and no context resampling is implied. |
| fET(x)、fPFN(x) 与末句 | 两个同单位标量输出供下一页融合。不同输入和学习器提供两种预测来源，但差异本身不证明误差独立，也不保证融合有利。 | Two scalar outputs in matching units feed the blend. Distinct sources do not establish independent errors or guaranteed ensemble gains. |

### 部署与外层选参对照（必须会解释）

| 外层折 / Fold | 树表示与候选列数 / Tree representation | q | TabPFN表示与列数 / Representation | TabPFN estimators |
|---|---|---:|---|---:|
| 1 | parent / 1086 | 0 | full / 435 | 4 |
| 2 | full / 435 | 1 | full / 435 | 4 |
| 3 | parent / 1086 | 0 | full / 435 | 4 |
| 4 | interaction / 869 | 0 | full / 435 | 4 |
| 5 | interaction / 869 | 0 | full / 435 | 2 |
| 完整开发集部署 / Deployment | interaction / 869 → 665 | 1 | small / 23 | 2 |

full 为 217 × 2 + 1 = 435；interaction 为 869；parent 表示在交互表示上再加 217 个母体描述符，共 1086。q = 0 是逐行等权，q = 1 是母体总量等权。TabPFN 的 n_estimators 是推断集成配置数，与 ExtraTrees 的 300 棵树含义不同。

Full has 435 columns; interaction has 869; parent adds 217 parent descriptors to reach 1,086. q = 0 gives equal row weights, while q = 1 gives equal total parent weights. TabPFN's estimator count describes inference ensembling, not 300 regression trees.

### 可能提问与双语回答

**14-1 ExtraTrees 与 Random Forest 有什么区别？ / How does ExtraTrees differ from Random Forest?**

中文：两者都平均多棵树。ExtraTrees 的关键区别是随机候选切分阈值；本项目配置没有开启 bootstrap。我们可以据机制解释为什么值得尝试，不能声称它在所有数据上优于随机森林；本项目表中随机森林母体 MAE 0.6815，点估计还略低于丰富树单支 0.6831。

English: Both average trees, but ExtraTrees randomises candidate thresholds. This project's configuration does not enable bootstrap. That motivates testing it, not universal superiority: the reported Random Forest parent MAE, 0.6815, is slightly lower than the rich-tree procedure's 0.6831.

**14-2 为什么不让两个分支用一样的特征？ / Why not use identical features for both branches?**

中文：学习器的表示适配性不同，我们让内层在候选表示中选择。部署选出 869/23，外层却选出其他组合，说明不能把某个特征维度宣称为普遍最优。没有证据说明“不同维度本身”单独造成提升。

English: Different learners may suit different representations, so inner selection chooses among candidates. Deployment selects 869/23 while outer folds choose differently. We cannot claim universally optimal dimensions or isolate dimension diversity as the cause of improvement.

**14-3 小数据为什么能使用 Transformer？ / Why can a Transformer be used with this small dataset?**

中文：预训练发生在本项目之外，本项目用已有模型根据训练上下文推断，并不从 1507 行中学出一个全新大型网络。小数据适用性是尝试它的依据，实际效果仍看本项目分组验证。

English: Pretraining occurs outside the project. We use an existing network with training context rather than estimate a new large network from 1,507 rows. Suitability motivates the candidate; grouped results assess its actual performance.

**14-4 “不微调”是否是因为微调一定更差？ / Does avoiding fine-tuning prove that fine-tuning would be worse?**

中文：不是。当前实验没有证明微调一定更差。我们选择了冻结推断流程，便于在现有数据与资源下实施和比较；不应把没有完成的微调实验说成已有负结果。

English: No. We have not shown that fine-tuning would be worse. Frozen inference is the implemented workflow; an unperformed fine-tuning comparison is not a negative result.

## 第 15 页 · Choose the blend on inner predictions, then refit

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| Inner 与 outer | 外层训练母体用于内层选模型；外层验证母体仅用于评估。这个层次沿用 Unit 01，本页只解释它在融合中的用途。 | Inner selection uses outer-training parents. Outer-validation parents assess the selected procedure. This applies, rather than reintroduces, Unit 01's protocol. |
| Out-of-fold predictions | 每条训练记录在充当内层验证行时，得到未用其母体拟合的分支预测。对某一候选参数，凑齐所有验证块后形成一列 OOF 预测。 | For a candidate configuration, each row receives a prediction when held out from fitting with its parent. Validation blocks form an OOF prediction column. |
| Align | 两列预测必须对应同一记录顺序、同一目标和同一分组。代码用 data_row 核对，不能按各模型自己排序的预测直接相加。 | Predictions must align on record IDs, targets and groups. The code checks data_row; independently sorted columns cannot simply be combined. |
| Candidate α | 五点网格 {0, 0.25, 0.50, 0.75, 1}。包括两种纯单支端点，因此内层可以拒绝融合。它是离散搜索，不是解析求全体实数最优。 | A five-point grid includes both pure branches, allowing selection to reject blending. It is a discrete search, not continuous optimisation. |
| Parent-equal MAE objective | 先对每个母体求平均绝对误差，再对母体求平均。与逐行 MAE 不同：每个母体最终票数相同。完整公式见本节下方。 | Averages absolute error within each parent and then across parents, giving parents equal votes rather than weighting them by row count. |
| Refit | 内层验证只是选参数。选好后，用全部当前外层训练母体重新拟合两个分支，不能把内层某一个小训练集模型直接当最终分支。 | Inner validation selects settings. Both branches are then fitted on the full current outer-training set, rather than retaining one smaller inner fit. |
| Freeze α | 当前外层验证预测过程中固定权重。不是冻结所有后续研究决策，也不是对每个查询动态挑最优 α。 | Weight remains fixed during that outer evaluation. It is not query-specific gating and does not freeze all later research decisions. |
| Held-out outer parents | 指当前外层折未参与训练的开发母体；每个母体在一轮五折中只进入一个外层验证块。不是独立保留集被拿来调参。 | Development parents excluded from the current outer-training fold. This does not use the separate holdout for tuning. |
| Full-development deployment fit | 外层评估之后，部署在全部 128 开发母体上重新进行内层选择，再拟合；得到 0.75/0.25。部署模型没有一个可直接称为“它的外层测试分数”的新分数。 | Deployment repeats inner selection on all 128 development parents and refits. That concrete fit does not receive a new outer-test score. |
| 0.75 与 0.25 | 分别乘在同单位预测上。选权的完整开发集内层分数是 0.6683，但这是选参数据上的分数，不能替换主表外层 0.6668。 | Coefficients on predictions in the same units. Its selection score is 0.6683, an inner score that cannot replace the main outer score of 0.6668. |
| Outer outcomes assess… | 合规流程中各折权重不看本折外层结果。不过反复看外层结果后决定研究哪些模型，仍可能产生更高层的研究选择偏差。 | Per-fold weight selection excludes its outer outcomes. Repeatedly inspecting outer results while choosing research directions can still introduce broader selection bias. |

母体等权误差：`ParentMAE = (1/G) Σg [(1/ng) Σi∈g abs(yi − yhat_i)]`。

这里 G 为评价样本中的母体数，ng 为该母体在该评价样本中的记录数。训练权重所用计数与评价权重所用计数各自在对应数据子集中计算，不从验证母体向训练泄漏计数。`q = 1` 的归一化行权重能够实现同样的母体等权聚合；它不意味着树的平方误差训练变成了 MAE 训练。

G counts evaluated parents and ng their evaluated records. Training and evaluation counts belong to their respective subsets. Normalised inverse-count row weights reproduce parent-equal aggregation, without changing the tree's squared-error training criterion to MAE.

### 可能提问与双语回答

**15-1 为什么不在训练集拟合预测上选 α？ / Why not select alpha from fitted training predictions?**

中文：模型看过这些标签，训练拟合误差通常偏乐观，也可能偏爱过拟合的分支。OOF 让选权依据更接近未见母体表现，但选参仍有不确定性。

English: Fitted predictions reuse seen labels and can favour an overfitting branch. OOF selection better reflects held-out-parent performance, although selection uncertainty remains.

**15-2 这算 stacking 吗？ / Is this stacking?**

中文：广义上属于用折外预测做组合，但实现是受约束的离散凸组合，没有训练一个可自由取负权或复杂非线性的元模型。应优先说 inner-OOF convex blending，避免老师误以为用了另一个神经网络。

English: Broadly it combines OOF predictions, but the implementation is constrained grid-based convex blending, not a freely fitted linear or nonlinear meta-model. Inner-OOF convex blending is the precise label.

**15-3 如果内层多个 α 一样好怎么办？ / What if weights tie?**

中文：代码先按保留 12 位小数的目标值比较，精确并列时偏好权重平方和较小的分散组合。这是确定性的平局规则，不是额外统计证据。

English: The code compares objective values rounded to twelve decimals, then prefers the smaller squared-weight sum when tied. This deterministic tie rule is not extra evidence for blending.

**15-4 0.25 是否会随输入改变？ / Does alpha change for each query?**

中文：当前部署模型不会。两个分支对不同输入给出不同预测，所以修正量可以不同、甚至变号；变化的是分支差值，不是融合权重。

English: Not in this deployment. Branch predictions vary with the query, so their difference and the correction can change sign while alpha stays fixed.

## 第 16 页 · Feature enhancement and fusion lower parent error

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| 横轴三个阶段 | Basic ExtraTrees、Rich ExtraTrees、ExtraTrees–TabPFN 是三个方案，不是同一个模型的训练轮次、时间点或学习曲线。连接线帮助阅读，没有连续插值含义。 | Three modelling procedures, not training epochs or a learning curve. The connecting line does not imply continuous interpolation between methods. |
| 纵轴 Parent-weighted MAE | 母体等权 MAE，越低越好。图用放大刻度展示差异，并非从零起画；应读 0.7469 等标注，不凭视觉陡峭程度判断提升。 | Parent-equal MAE, lower is better. The vertical scale is zoomed rather than zero-based; labelled values carry the comparison. |
| 0.7469 | 23 维基础 ExtraTrees 的主表外层结果，是整个总提升的比较基准，不是训练误差。 | Main outer result of the basic 23-feature tree, used as the reference for total improvement. |
| 0.6831 | 内层可选丰富表示与训练权重的树流程。实际各折选了 435、869 或 1086 列及不同 q，不等于固定 869/q1。 | The rich-tree selection procedure, which chooses varying representations and q values within folds, rather than fixed 869/q1. |
| 0.6668 | 两分支自适应融合流程的主表外层结果。每个种子先汇总五折 OOF 记录算指标，再对三种子指标平均；不是先平均三种子预测再算一次。 | Each seed's five outer OOF blocks are pooled for scoring, then the three seed scores are averaged. Predictions are not first averaged across seeds. |
| 8.54% | `(basic − rich) / basic × 100%`，使用未舍入结果计算。比较对象是 rich tree 相对 basic；不能拿它当融合的全部提升。 | Relative reduction of the rich-tree procedure against basic ExtraTrees, calculated using unrounded values. |
| 融合额外约 2.39% | `(rich − blend) / rich × 100%`，绝对误差差约 0.0163。分母不同，因此 8.54% + 2.39% 不等于总提升 10.73%。 | Additional relative reduction against the rich tree; about 0.0163 absolute. Different denominators mean the two percentages cannot simply be added. |
| −0.0801 | `MAE_blend − MAE_basic`，负值代表融合更好。与 0.0801 的“降低量”只是符号约定不同。 | Blend minus basic-tree MAE. Negative favours the blend; a positive reduction magnitude uses the opposite sign convention. |
| 95% CI [−0.1366, −0.0276] | 报告采用母体层面的配对 bootstrap：同一批母体、两种模型误差一起重采样，保留配对关系。不是逐行独立 bootstrap，不是新药单条预测区间。 | A parent-paired bootstrap interval for a performance difference, preserving both models' errors for sampled parents. It is not a query prediction interval. |
| 区间全低于零 | 在本分析设定下支持融合优于基础树；不意味着未来每个母体都更好，也不消除多轮探索与多重比较的限制。 | Supports improvement over the basic tree within this analysis, not improvement for every future parent or immunity to research-selection bias. |
| Rich / TabPFN 区间跨零 | 对 rich 的区间约 [−0.0370, 0.0001]，对 TabPFN 约 [−0.0478, 0.0178]。证据不足以确认优于这些强单支；跨零也不是证明完全等效。 | Their intervals include zero, so superiority is unconfirmed. Including zero does not establish equivalence either. |
| Three-seed range | 0.6635–0.6690 是三次训练种子的点估计范围，下一页进一步解释。不是 95% CI，也不是五个外层折的范围。 | A range across three training-seed scores, not a confidence interval or a range across five folds. |

### 可能提问与双语回答

**16-1 这是不是严格消融？ / Is this a controlled ablation?**

中文：这张主图是方案阶段比较。基础到丰富树同时改变了可选表示、权重及选参流程，不能把总差异严格分解为每个组件的独立效应。单组件问题需要查看同一 pilot 协议的受控比较，不能混加不同层级分数。

English: It is a modelling-stage comparison. Representation, weighting and selection change together, so the difference does not isolate each component. Controlled pilot comparisons must stay within their own protocol.

**16-2 “显著”到底说明什么？ / What does statistical significance establish here?**

中文：这里指相对基础树的配对差值区间不含零。它不说明效应一定很大，不说明所有强模型都输，也不说明独立测试已经通过。我们同时报告点估计、区间和探索性范围。

English: The paired interval against the basic tree excludes zero. That does not establish a large effect, superiority over every strong model, or independent-test confirmation. We report estimates, intervals and exploratory scope together.

**16-3 bootstrap 为什么按母体？ / Why bootstrap parents rather than rows?**

中文：同一母体的多条记录相关，目标又是平均新母体表现。按行抽样会把相关记录当独立样本；按母体配对抽样更符合评价单位。报告图注为 10,000 次，不要与通用工具函数默认的 2000 次混用。

English: Rows within a parent are dependent, and the target unit is the parent. Parent-paired resampling matches that unit. The reported comparison uses 10,000 draws; the generic utility's 2,000-draw default is a different setting.

**16-4 81 个母体改善，是否能说每个都更好？ / Do 81 improved parents mean universal improvement?**

中文：不能。保存结果中相对基础树是 81 改善、1 相同、46 变差。平均改善与逐母体保证是不同结论。

English: No. Saved counts against the basic tree are 81 better, one tied and 46 worse. Average improvement is not a per-parent guarantee.

## 第 17 页 · The blend leads the four reported metrics

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| 雷达图四个方向 | 顶部 Parent MAE、右侧 Row MAE、底部 RMSE、左侧 R²。各轴表达不同指标；不能把多边形面积当正式综合得分。 | Top: parent MAE; right: row MAE; bottom: RMSE; left: R². Polygon area is not an officially defined composite score. |
| 三个误差轴反转 | 对误差使用 `(最大误差 − 当前误差)/(最大误差 − 最小误差)`。因此误差越小，归一化半径越大。 | Error scores use reversed min–max scaling, so lower errors produce larger radii. |
| R² 轴 | 使用 `(当前 R² − 最小 R²)/(最大 R² − 最小 R²)`。R² 本身越大越好；不需要反转。 | R² uses ordinary min–max scaling because larger raw R² is better. |
| [0,1] 与 13 种方案 | 范围由完整 13 方法表确定，不只用图中五条线。1 是当前表中最优，不是百分之百准确；换比较集合会改变视觉半径。 | Bounds use all thirteen methods, not only the five shown. One means best in this table, not perfect accuracy. Changing the benchmark set changes the radii. |
| 五条图例 | Basic 灰色虚线、SOLAR-H 紫色点线、Rich 树棕色、TabPFN 蓝色、融合青绿。颜色用于识别，线型也辅助区分。SOLAR-H 只作为对照，不在此重讲原理。 | Five profiles identify basic, SOLAR-H, rich tree, TabPFN and blend. Colour and line style identify models; SOLAR-H is a comparator here. |
| 0.6668 Parent-weighted MAE | 先母体内平均再母体间平均，衡量平均母体误差。不能读成“66.68% 的错误率”或“66.68% 准确”。 | Error averaged equally across parents, not an error percentage or classification accuracy. |
| 0.6510 Row MAE | 所有记录的绝对误差平均，记录多的母体贡献更大。它比 Parent MAE 小，不意味着计算错，只说明两种聚合不同。 | Absolute error averaged across records, giving heavily sampled parents more influence. Its difference from parent MAE is expected. |
| 0.8842 RMSE | 先平方残差、平均，再开方；大误差被放大。与 MAE 同为 log₁₀ 单位。不要说只有它才反映泛化，四项都来自同一折外预测。 | Root mean squared error emphasises large residuals and retains log₁₀ units. It uses the same OOF predictions as the other metrics. |
| 0.5234 R² | `1 − SSE/SST`，与评价数据上的常数均值预测作比较。不是准确率、概率或 Pearson 相关系数；可能为负。 | One minus residual-to-total sum-of-squares ratio. It is not accuracy, probability or Pearson correlation, and can be negative. |
| 四项 best point estimates | 在已报告方案及该协议中，融合四项原始指标最优。四项由同一组误差导出，相关，不能当作四次独立验证。 | Best raw point estimates among reported procedures under this protocol; correlated metrics are not independent confirmations. |
| 10.73% | 用未舍入 `0.746918…` 与 `0.666798…` 计算总相对降低，不是 R² 增长 10.73 个百分点。 | Total relative parent-MAE reduction from unrounded results, not an R² percentage-point gain. |
| Backup A、Hover / focus | 原页保留了旧版 Backup A 提示，但当前 26 页没有单独的 Backup A。不要现场找不存在的页；本手册附录收录完整表，原文件为 v2-model-comparison.csv。悬停仅展示已有原始值。 | Backup A is a legacy caption; the current 26-slide deck has no such page. Use this handbook's full table or the source CSV. Hover reveals existing raw metrics. |

关键指标：`RowMAE = Σ abs(y − yhat)/N`；`RMSE = sqrt[Σ(y − yhat)²/N]`；`R² = 1 − Σ(y − yhat)² / Σ(y − mean(y))²`。主表对每种子汇总五折 OOF 后计算，再平均三种子指标；不把折平均 R²、合并 OOF R²、平均预测后的 R² 混用。

Metrics are calculated on each seed's pooled five-fold OOF records, then averaged across seeds. Averaging fold R² values, scoring pooled OOF records, and scoring seed-averaged predictions are different operations.

### 可能提问与双语回答

**17-1 0.6668 log 单位相当于多少倍？ / What does 0.6668 log units mean in concentration terms?**

中文：10^0.6668 约为 4.64，可作为十进制对数绝对误差的乘性量级直觉。因为这里先母体平均、再种子平均，它不是“每条都在 4.64 倍内”，也不是 95% 保证或置信区间。

English: Ten to the power 0.6668 is about 4.64, giving multiplicative intuition for the log-error scale. It is not a bound for every prediction or a ninety-five-percent guarantee.

**17-2 R² 只有 0.5234，还能用吗？ / Is an R² of 0.5234 useful?**

中文：用途取决于决策容忍度。当前可以支持候选筛查与比较的探索，但仍有较大误差，不能把它替代定量实验确认。最终系统与局限由 Haoyang 展开，我只据当前折外指标说明能力。

English: Usefulness depends on decision tolerance. The model may support exploratory screening, but substantial errors remain and quantitative decisions need experimental confirmation. I limit the claim to the current OOF evidence.

**17-3 为什么不只展示最好看的指标？ / Why report four metrics?**

中文：Parent MAE 与任务的母体泛化单位一致；Row MAE 便于观察逐行误差；RMSE 强调极端误差；R² 提供相对常数基准的拟合度。它们互补，但不消除选择偏差。

English: Parent MAE matches the generalisation unit; row MAE describes record-level error; RMSE emphasises extremes; R² compares against a constant baseline. They provide complementary views without removing selection bias.

**17-4 独立测试为什么没报？ / Why is no independent holdout score reported?**

中文：这一轮没有运行或报告该保留集的确认性结果，所以不能编造原因或分数。我们明确把结论限定为开发集探索；下一步应在冻结完整流程后完成独立确认。

English: This round has no reported confirmatory holdout result, so I should not invent a score or an explanation for it. The claim remains exploratory; independent confirmation should follow a frozen procedure.

## 第 18 页 · Blend gains persist across tested weights and seeds

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| 横轴 TabPFN weight α | 从 0 到 1；0 是纯树，1 是纯 TabPFN。树系数为 1 − α，不要把横轴反读。 | Alpha is the TabPFN share; the tree share is one minus alpha. Endpoints are the pure branches. |
| 纵轴 0.66–0.69 | Parent MAE，越低越好；缩放坐标用于看小差异。图中没有误差条，不能仅凭线形判断某两点差异显著。 | A zoomed parent-MAE axis. The curve has no uncertainty bars, so its shape does not establish significant pairwise differences. |
| 五个圆点与连接线 | 圆点是实际测试的五种固定权重；折线只是连接，不代表搜索了中间所有实数或证明了平滑的真实风险函数。 | Points are the five evaluated fixed weights; connecting lines do not establish continuous optimisation or a smooth risk function. |
| 0.6831、0.6827 两端 | 同一折外分支预测作为纯树、纯 TabPFN 时的分数。这里纯树本身仍可在折内自适应选表示与 q。 | Pure-branch results from the same OOF predictions. The tree endpoint remains an internally selected procedure. |
| 0.6734、0.6708、0.6732 | α = 0.25、0.50、0.75 的固定权重结果。中间三点均低于两端，说明这些混合在当前比较中取得更好点估计，不保证其他权重或新数据也如此。 | Intermediate fixed blends outperform endpoints in point estimates here, without guaranteeing performance for untested weights or new data. |
| Adaptive 虚线 0.6668 | 各折根据内层 OOF 分别选择 α 的流程；不是固定 α = 0.25 的曲线点，不是连续网格的理论最优值。 | A procedure selecting alpha separately within each fold, not the fixed 0.25 point or a continuous optimum. |
| Three training seeds | 17、42、2026 影响树随机化及 TabPFN 的推断集成随机性。分组外层划分固定；选参用既定 selection seed，不能当成三次独立重新划分。 | Seeds affect tree randomisation and TabPFN inference ensembling. Group splits are fixed, and selection uses its fixed seed; these are not three independent re-split experiments. |
| Range 0.0056 | 未舍入最大值减最小值约 0.005558。不是标准差、误差条或置信区间。三点不足以覆盖所有随机性。 | The maximum minus minimum is about 0.005558, not a standard deviation or interval estimate. Three seeds do not cover all randomness. |
| Five fold weights | Fold 1–5 的 α 为 0.25、0.25、0、0.25、0.50。第 3 折等于不用 TabPFN，该折不能用来声称“融合总优于单模”。 | Fold three selects no TabPFN contribution, showing the procedure can reject blending. |
| 部署 0.25 的独立说明 | 完整开发集的内层选权，与外层五个权重的平均或投票无关；不是因为 0.25 在图中最低，也不是因为它恰好出现三次。 | Selected from inner OOF on the full development set, not averaged or voted from outer choices and not chosen from the plotted minimum. |

| 固定α / Fixed α | 母体等权MAE / Parent-equal MAE |
|---:|---:|
| 0.00 | 0.683116 |
| 0.25 | 0.673418 |
| 0.50 | 0.670780 |
| 0.75 | 0.673232 |
| 1.00 | 0.682656 |

| 训练种子 / Training seed | 母体等权MAE / Parent-equal MAE |
|---:|---:|
| 17 | 0.663485 |
| 42 | 0.667866 |
| 2026 | 0.669043 |

### 可能提问与双语回答

**18-1 为什么不用图上更好的 0.5 部署？ / Why not deploy the plotted best fixed weight, 0.5?**

中文：曲线用的是外层预测，按它选权会把评估数据拿来调参。部署按完整开发集的内层预测选出 0.25。0.5 不是错误权重，但不能由这张外层曲线合法地确定它。

English: The curve uses outer predictions, so selecting from it tunes on evaluation data. Deployment chooses 0.25 from full-development inner predictions. The issue is the selection source, not that 0.5 is inherently wrong.

**18-2 自适应虚线更低，是否证明一定更稳健？ / Does the lower adaptive line prove greater robustness?**

中文：只说明这一次规定流程的平均误差更低。需要更多划分、外部数据及不确定性分析才能扩大为广泛稳健性结论。

English: It shows lower average error for this implemented procedure on this evaluation. Broader robustness requires more splits, external data and uncertainty analysis.

**18-3 为什么 Fold 3 不用 TabPFN？ / Why is TabPFN omitted in fold three?**

中文：内层候选的目标值支持 α = 0。不能仅从最终权重猜测具体化学原因，除非再检查该折构成与预测。重要的是候选包含端点，使流程能避免强制融合。

English: Its inner objective selects zero. The weight alone does not identify a chemical cause. Including endpoints lets the procedure avoid forced blending.

**18-4 如果换成更细网格呢？ / Would a finer grid improve the model?**

中文：可能得到不同内层最优值，也可能增加小样本选权噪声。当前只完成步长 0.25 的主比较，不能把更细网格的假设收益说成结果；验证仍要嵌套在训练范围内。

English: It could change the selected weight or increase selection noise. A finer grid has no reported gain here and would still require selection within the training hierarchy.

## 第 19 页 · Drug structure and pair interactions dominate TreeSHAP

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| Deployed tree attribution | 解释对象是完整开发集拟合的 ExtraTrees 分支。不是融合全模型，也不是 TabPFN 的注意力可视化。 | Explains the deployed ExtraTrees component, not the entire blend or TabPFN attention. |
| TreeSHAP | 将单次树输出相对基线的偏移分配给各特征。加法关系为 `fET(x) = φ₀ + Σj φj(x)`；正负表示推高或压低模型预测，不是物理作用方向。 | Allocates the tree output's deviation from a reference across features. Signs indicate contributions to predictions, not physical effects. |
| φ₀ 基线 | 保存值约 −1.1632，是解释器的参考输出，不是标签零点、预测误差或某个药物实测值。 | The saved reference output is about −1.1632, not a target zero, prediction error or observed drug value. |
| tree_path_dependent | 当前设置依据树路径中的训练记录信息处理背景分布。相关描述符与冗余交互仍会影响归因分配，不能把它当独立因果干预。 | Uses training-path information for its background distribution. Feature dependence and redundancy still affect attribution allocation. |
| 227 records | 解释子样本，来自开发数据，并非 227 个母体、227 条独立测试或全部1507行。不能仅从数字推断每母体抽样完全一样多。 | A development explanation subset, not 227 parents or independent tests. Counts need not be identical across parents. |
| 128 development parents | 子样本覆盖全部开发母体。覆盖不等于均匀覆盖化学空间，也不等于已覆盖未来母体。 | Covers every development parent, not necessarily chemical space uniformly or future parents. |
| 665 retained inputs | 部署树对869候选列做训练中位数插补与零方差过滤后的列数。原始四组大小不能不加筛选地套到665列上；各折保留数也可能变化。 | Deployment columns after imputation and zero-variance filtering. Original block sizes cannot be reused unchanged after filtering, and fold counts can differ. |
| 四条横向组条 | Drug descriptors、Pair interactions、Solvent descriptors、Temperature。先按组汇总有符号贡献，取净贡献的绝对量，再按母体等权平均。它不是把所有单特征绝对值简单相加。 | Four groups aggregate signed feature contributions, then take absolute net contributions and average equally across parents, rather than summing individual absolute attributions. |
| Drug 0.4660 | 这一解释样本与已拟合树中，药物组的平均绝对净归因最大。不能据此宣称模型已经测量晶格能，或药物结构解释了46.6%物理效应。 | Largest average absolute net group attribution in this fitted model and sample. It does not measure lattice energy or establish a physical percentage. |
| Interactions 0.4324 | 交互组较大，说明树输出依赖这些输入。不能单凭归因证明加上交互提升了泛化；那个问题要看控制其他条件的实验。 | Indicates dependence of tree predictions on interaction inputs, not independent proof that adding them improves generalisation. |
| Solvent 0.0841 | 原始溶剂组较小，不等于溶剂不重要；其信息还出现在交互组，且归因受样本范围和相关性影响。 | Smaller direct solvent attribution does not imply solvent irrelevance: solvent information is also present in interaction features. |
| Temperature 0.0334 | 当前模型/样本上的平均绝对贡献，不是每升高1°C的斜率；不能说“温度只起3%作用”或否定同体系温度响应。 | An average absolute contribution, not a per-degree slope. It cannot establish a three-percent temperature effect or dismiss within-pair responses. |
| 横轴与四舍五入 | 横轴单位为 log₁₀ 溶解度，越长表示平均归因幅度越大，不表示模型越好。四个数之和约1.016，既不是100%，也不直接等于平均误差。 | Axis values are log-solubility attribution magnitudes. Longer is not better performance; the sum is neither a percentage nor mean error. |
| Noncausal、not percentages | 预测解释、泛化评价、因果识别是三类问题。树局部加法重构正确，只能检验数值分解一致，不能验证化学机制或测试泛化。 | Attribution, generalisation and causality are different questions. Accurate additive reconstruction validates the decomposition's arithmetic, not a chemical mechanism. |

用符号表达页面口径：对组 k 定义 `Φik = Σj∈k φij`，对每母体的解释行计算 `mean_i∈g abs(Φik)`，最后对母体平均。组内正负贡献可能抵消，因此 `abs(Σ φ)` 与 `Σ abs(φ)` 不同。更细采样与逐行 SHAP 数据未随冻结 JSON 一并提供；本稿不臆造每个母体的样本行数或保留列的组内数量。

The group-net convention uses the absolute value after summing signed feature contributions. Within-group cancellation makes it different from a sum of absolute values. The frozen JSON does not supply all row-level SHAP values or per-group retained counts; those details are not invented here.

### 可能提问与双语回答

**19-1 为什么不能用这张图解释整个融合？ / Why does this not explain the whole blend?**

中文：当前只算了树分支的 TreeSHAP。融合还含25%的TabPFN输出；即使线性组合具有可加结构，也要在一致背景和定义下解释两个分支，才能讨论完整归因。不能直接把树SHAP乘0.75就称全部解释。

English: Only the tree component is explained. The blend also contains TabPFN. A complete explanation would require compatible explanations for both branches; multiplying tree SHAP by 0.75 alone does not provide it.

**19-2 SHAP 大能否证明因果或“特征必要”？ / Does large SHAP establish causality or necessity?**

中文：不能。它说明既定模型如何使用相关特征。因果需要额外识别假设或干预；必要性需要受控移除/替换后的泛化比较。SHAP也不等于特征与标签的相关系数。

English: No. It describes feature use by a fitted model. Causality needs identification or intervention; necessity needs controlled removal or replacement and evaluation. SHAP is not a feature–target correlation coefficient.

**19-3 温度条最小，会不会与前一成员矛盾？ / Does low temperature attribution contradict the previous speaker?**

中文：不矛盾。这里是跨解释样本的预测归因幅度；前一成员讨论同一配对内温度关联或结构–温度分解，问题和统计量不同。我只解释这个区别，具体斜率与识别假设由 Chunsheng 回答。

English: No. This is cross-sample attribution magnitude; the previous section addresses within-pair association or structure–temperature decomposition. They estimate different quantities. Chunsheng can explain that slope and its assumptions.

**19-4 为什么组内先求和？ / Why sum within groups before taking absolute values?**

中文：本图回答功能组对一次预测的净推动幅度，保留组内正负抵消。若先取各特征绝对值，回答的是另一种总活动幅度，并会改变数值与排名的含义，不能把两者混着引用。

English: The plot measures each group's net push on a prediction, retaining internal cancellation. Summing individual absolute values measures a different form of activity and cannot be cited interchangeably.

## 第 20 页 · TabPFN adjusts the tree prediction in both directions

### 全部内容要素

| 要素 / Element | 中文详解 | English explanation |
|---|---|---|
| Deployed blend 0.75/0.25 | 这页使用实际部署比例，两个例子都用同一个α。不是现场看实测值后逐样本调权。 | Both examples use the same deployed weight, not weights adjusted after seeing their targets. |
| Both cases use acetone | 两个案例溶剂相同，但药物和温度都不同。它们不能作为“只改变温度”的受控对照。 | Same solvent but different drugs and temperatures; this is not a controlled temperature-only comparison. |
| Erythritol 13.2°C | 赤藓糖醇案例，冻结记录索引23。索引只是定位记录，不能读成分子量或样本量。 | Erythritol at 13.2°C, saved data-row index 23; the index is an identifier, not a chemical property. |
| Dane salt 70.2°C | 对羟基苯甘氨酸 Dane 盐，记录索引3。名称中的salt是样本化合物名称的一部分，不能由此假定所有盐效应都被模型完整表达。 | A named Dane-salt compound at 70.2°C, saved row index three. Its name does not guarantee full modelling of salt effects. |
| Observed | 实测目标，用于读出偏差。部署推断时本来未知；不参与为本条查询选择α。 | The observed target used to inspect error, unavailable when predicting the query and not used to select its weight. |
| ExtraTrees、TabPFN、Fusion | 两个分支各一条预测与一条凸组合结果。青绿融合点一定落在棕色树点与蓝色TabPFN点之间，不一定最接近实测。 | Two branch outputs and their convex blend. The blend lies between the branch points, not necessarily closest to the observation. |
| 两图横轴 | 均为 log₁₀ 溶解度，横轴向右数值更大、预测更可溶；两图范围不同且都放大，不能直接比较两图的屏幕距离。 | Log-solubility axes increase to the right. Both are zoomed and have different limits; pixel distances are not comparable across panels. |
| 纵向四行 | 行位置只是模型/实测类别，不是另一连续变量、重复实验次数或时间顺序。 | Vertical positions label observed and model categories, not time or a second numeric variable. |
| −0.0553 | 赤藓糖醇：`0.25 × (−2.716411 − (−2.495399)) ≈ −0.055253`，融合从树向更低溶解度移动。负数不代表绝对误差为负。 | Erythritol's correction is negative, moving the tree prediction downward; it is not a negative absolute error. |
| +0.0199 | Dane 盐：`0.25 × (−1.847169 − (−1.926894)) ≈ +0.019931`，向更高溶解度移动。正号不保证改善，只说明方向。 | The positive correction moves the Dane-salt prediction upward; its sign alone does not guarantee improvement. |
| fitted development examples | 两例来自已用于部署拟合的开发数据；可能表现得比未见数据乐观。只能解释算式与观察到的模型行为，不能替代折外或独立测试。 | Both come from data used to fit the deployed model, so they may be optimistic. They illustrate arithmetic and fitted behaviour, not generalisation. |
| 双向修正与结论 | 固定α也能产生不同方向，因为两支差值随x改变。两例融合优于树，但都不如相应TabPFN单支；不能说“每条都融合最优”。 | Fixed alpha allows opposite corrections because the branch difference varies with x. Both blends beat the tree here but not their TabPFN branch. |

| 案例 / Case | 实测 / Observed | Tree | TabPFN | Blend | ΔPFN |
|---|---:|---:|---:|---:|---:|
| 赤藓糖醇 / Erythritol | -2.692481 | -2.495399 | -2.716411 | -2.550652 | -0.055253 |
| Dane盐 / Dane salt | -1.843451 | -1.926894 | -1.847169 | -1.906962 | 0.019931 |

| 案例 / Case | 树绝对误差 / Tree AE | TabPFN AE | Blend AE |
|---|---:|---:|---:|
| 赤藓糖醇 / Erythritol | 0.197082 | 0.023930 | 0.141829 |
| Dane盐 / Dane salt | 0.083442 | 0.003717 | 0.063511 |

绝对误差由冻结算例重新按定义计算，便于核对；不是新增测试实验。 / Absolute errors are arithmetic checks of the saved examples, not new test results.

### 可能提问与双语回答

**20-1 两个例子里TabPFN更准，为什么还要树？ / If TabPFN is better in these examples, why keep the tree?**

中文：选出来的拟合案例不代表总体。融合的选型依据是母体分组OOF结果与内层选权。主表TabPFN约0.6827，融合约0.6668，但两者差值区间跨零，因此不能反向保证融合逐条更准。

English: Selected fitted examples do not represent the population. Selection relies on grouped OOF predictions. The blend has a better overall point estimate than TabPFN, but their interval crosses zero and no per-query guarantee follows.

**20-2 这是残差学习或动态门控吗？ / Is this residual learning or dynamic gating?**

中文：不是。TabPFN没有用树残差作为训练标签，α也不是另一个模型按输入生成。`tree + α(PFN − tree)`只是固定凸组合的代数重写。

English: No. TabPFN is not trained on tree residuals, and alpha is not generated by a gating model. Tree plus alpha times the branch difference is an algebraic rewriting of the fixed blend.

**20-3 能说TabPFN识别出了热力学促溶机理吗？ / Can we say TabPFN identified a thermodynamic mechanism?**

中文：不能仅由两组预测证明内部机理。我们观察到两支预测不同且融合向实测靠近，但注意力、热力学因果链或晶格作用都没有由这页识别出来。

English: Not from these predictions alone. We observe differing outputs and a movement toward the target, but the slide does not identify an attention mechanism, thermodynamic causal chain or lattice contribution.

**20-4 修正0.0553是否很大？ / How large is a 0.0553 correction?**

中文：赤藓糖醇的浓度预测相对树乘以10⁻⁰·⁰⁵⁵³，约0.881，也就是向下约12%；Dane盐约乘1.047，向上约4.7%。这是预测位移，不是泛化误差降低百分比或实测温度效应。

English: Erythritol's concentration prediction is multiplied by about 0.881, roughly twelve percent lower; the Dane-salt prediction by about 1.047. These are prediction shifts, not generalisation-error reductions or causal temperature effects.

## 附录 A · 全部数值与层级速查

### 主表的十三种方法

| Method | Parent MAE ↓ | Row MAE ↓ | RMSE ↓ | R² ↑ |
|---|---:|---:|---:|---:|
| ExtraTrees–TabPFN | 0.6668 | 0.6510 | 0.8842 | 0.5234 |
| TabPFN + dual trees | 0.6729 | 0.6631 | 0.8882 | 0.5191 |
| Five-branch ensemble | 0.6767 | 0.6568 | 0.8899 | 0.5172 |
| Random Forest (869D) | 0.6815 | 0.7057 | 0.9254 | 0.4780 |
| TabPFN v2 | 0.6827 | 0.6698 | 0.9117 | 0.4933 |
| Rich, parent-weighted ExtraTrees | 0.6831 | 0.6720 | 0.8981 | 0.5083 |
| CatBoost (869D) | 0.6931 | 0.7168 | 0.9462 | 0.4542 |
| SOLAR-H | 0.7164 | 0.7520 | 1.0016 | 0.3884 |
| RBF-SVR (869D) | 0.7226 | 0.6600 | 0.9125 | 0.4924 |
| Multi-view Kernel Ridge | 0.7277 | 0.7388 | 0.9501 | 0.4497 |
| Basic ExtraTrees (23D) | 0.7469 | 0.7491 | 0.9730 | 0.4229 |
| TabM (869D) | 0.7694 | 0.7679 | 1.0104 | 0.3777 |
| Ridge (23D) | 0.8746 | 0.9155 | 1.2087 | 0.1094 |

主表标签“Rich, parent-weighted ExtraTrees”是报告名称；解释其0.6831时必须补充“各外层折内选择表示及权重”的真实流程。不要据标签断言所有折q都为1。

The report's rich-tree label does not override the saved per-fold selections. Explain its score as an adaptive procedure, not uniformly q = 1.

### 需要背准的配对差值

| 对照 / Comparator | Δ parent MAE | 95% CI |
|---|---:|---|
| Basic ExtraTrees | -0.080120 | [-0.136624, -0.027557] |
| Rich ExtraTrees | -0.016317 | [-0.037046, 0.000105] |
| TabPFN | -0.015858 | [-0.047780, 0.017830] |
| Three-branch blend | -0.006054 | [-0.020058, 0.007644] |
| Five-branch blend | -0.009913 | [-0.033420, 0.013303] |

所有差值均为融合减对照，负值倾向融合更好；rich_vs_basic另行记为丰富树减基础树。比较区间的取值来自冻结结果，不把通用函数默认参数当作该报告的实际抽样配置。

### 三种容易混用的分数

| 分数 | 中文范围 | English scope |
|---|---|---|
| 0.6668 | 三种子主表外层融合流程 | Main outer blend procedure, averaged over seed-specific metrics |
| 0.6683 | 完整开发集内层选权目标 | Full-development inner weight-selection objective |
| 0.6734 | 外层预测统一固定α=0.25 | One fixed alpha of 0.25 applied across outer folds |

它们来自不同数据角色和选择规则，不能互相替代，也不能称为同一模型“结果不一致”。

These scores come from different data roles and selection rules, rather than inconsistent calculations of one quantity.

## 附录 B · 公式与术语追问

### 单棵树怎样利用权重？ / How does a tree use sample weights?

中文：对节点A，加权均值为 `μA = Σi∈A wiyi / Σi∈A wi`，平方误差准则可写成 `Σi∈A wi(yi − μA)²`。候选切分比较左右子节点后的加权误差下降，叶节点输出加权均值。母体等权改变影响，不会让每个母体产生一棵独立的树。

English: A node predicts its weighted target mean. Candidate splits compare reductions in weighted squared residuals, and leaves output weighted means. Parent weights change influence; they do not create one separate tree per parent.

### Bagging、boosting、blending有什么区别？

中文：bagging强调不同采样下拟合多个模型再组合；boosting按序拟合并修正前一轮损失；这里ExtraTrees是随机化树集成且未开启bootstrap，随后对树分支与TabPFN做凸融合。不能因为都有“多模型”就称为boosting。

English: Bagging combines fits across resampled data; boosting fits sequentially against previous errors. Here randomised trees are averaged without enabled bootstrap, then blended with TabPFN. Multiple models do not automatically imply boosting.

### 为什么在log空间融合？ / Why blend in log space?

中文：训练标签与主指标都在log₁₀溶解度空间，两支单位一致。若浓度分别为SET、SPFN，则 `10^[(1−α)log10 SET + αlog10 SPFN] = SET^(1−α) SPFN^α`，是原浓度的加权几何平均，不是算术平均。反变换也不自动保证浓度空间均值无偏。

English: Both branches are trained and evaluated in log space. The inverse-transformed convex blend is a weighted geometric mean of concentrations, not their arithmetic mean, and is not automatically an unbiased concentration mean.

### 权重q与融合α怎样区分？ / How do q and alpha differ?

中文：q控制样本权重随母体计数衰减的强度；α控制两个分支的输出比例。q=0仍可α>0，α=0也可q=1。二者不是同一层的超参数。

English: q controls how training-example weights decay with parent counts. Alpha controls prediction mixing. Either can vary independently of the other.

### “互补”是否等于误差独立？ / Does complementarity mean independent errors?

中文：不是。两个模型可以高度相关但仍在部分样本上提供不同方向或幅度的误差。当前融合的支持来自规定OOF流程的结果；不同学习器名称、两条案例或相关系数本身都不能证明稳定的统计独立。

English: No. Highly correlated models can still differ on some records. Support for this blend comes from the specified OOF comparison, not model names, two examples or a claim of independent errors.

### 部署参数还包括什么？ / Which other deployment parameters matter?

中文：树300棵、max_depth=None、min_samples_leaf=2、max_features=0.7、q=1；None表示没有显式最大深度限制，不表示树无限生长。TabPFN选small、n_estimators=2，输出均值。它的两个推断集成成员不是两份独立数据，也不是两种化学模型。

English: The tree uses 300 estimators, no explicit maximum depth, a minimum of two rows per leaf, max_features 0.7 and q = 1. TabPFN selects small with two inference ensemble members and mean output. These are not two independent chemical datasets.

## 附录 C · 现场答辩避免混用的表达

| 不准确的说法 | 建议中文表述 | Suggested English |
|---|---|---|
| 所有折都用869维＋母体等权 | 部署选择869/q1；各外层折在内层自适应选择 | Deployment selects 869/q1; outer folds select internally. |
| TabPFN一直只用23维 | 23维是部署选择，外层各折选的是full | Twenty-three columns describe deployment; outer folds selected full. |
| 665列是最优特征 | 665列是部署零方差过滤后的保留列 | They are columns retained by deployment variance filtering. |
| 我们从零训练了TabPFN | 使用公开v2 checkpoint，未做项目梯度微调 | We use a public v2 checkpoint without project gradient fine-tuning. |
| TabPFN不学习数据 | 它使用带标签训练上下文，但不更新本项目checkpoint参数 | It uses labelled context without project-specific checkpoint updates. |
| q=1使树最小化母体MAE | q=1平衡树训练影响，选参和融合按母体MAE评价 | q = 1 balances tree fitting; selection uses parent MAE. |
| 融合显著优于所有单支 | 相对基础树区间不跨零，对强单支仍跨零 | The interval excludes zero against basic, but crosses zero against strong branches. |
| 三种子证明对任何划分稳定 | 固定划分下三种训练种子变化较小 | Variation is limited for three training seeds on the fixed split. |
| 0.25是普遍最优权重 | 是完整开发集内层选择的部署权重 | It is the deployment weight selected on full-development inner predictions. |
| SHAP条是百分比或因果效应 | 是树分支的平均绝对净归因，单位log₁₀ | It is mean absolute net tree attribution in log units. |
| 两案例证明TabPFN识别物理机理 | 两案例说明输出差异和固定权重的计算行为 | They illustrate differing outputs and fixed-weight arithmetic. |
| 33母体测试已经确认改善 | 独立保留集尚未确认本轮探索结果 | The independent holdout has not confirmed this exploratory result. |

## 附录 D · 23列中的11种基础描述符

下面11项对药物和溶剂各计算一次，再加温度，得到23列。它们同时属于丰富描述符中的相关性质，但丰富表示还含许多其他描述符。此表解释输入含义，不宣称每一项都有单独验证的预测增益。

Each descriptor is computed for both molecules, then temperature is appended. These definitions do not establish a separately tested benefit for every feature.

| 名称 / Name | 中文含义 | English meaning |
|---|---|---|
| MolWt | 分子量，通常按g/mol理解；反映分子大小的一方面，不等于分子体积或晶格能。 | Molecular weight, conventionally in g/mol; a size-related quantity, not molecular volume or lattice energy. |
| MolLogP | 计算估计的辛醇/水分配系数的对数，作为亲脂性描述符。不是本任务的log溶解度标签。 | Estimated log octanol/water partition coefficient, describing lipophilicity rather than the target log solubility. |
| TPSA | 拓扑极性表面积，常用Å²；反映极性原子对表面积的描述符估计，不是显式三维溶剂可及面积。 | Topological polar surface area, commonly in square angstroms, rather than explicit 3D solvent-accessible area. |
| HBD | 氢键供体数量，提供潜在供氢能力的计数；不代表实际溶液中形成了多少根氢键。 | Hydrogen-bond donor count, not the number of bonds actually formed in solution. |
| HBA | 氢键受体数量，提供潜在受氢能力的计数；具体作用取决于配对与环境。 | Hydrogen-bond acceptor count; actual interactions depend on the partner and environment. |
| RotatableBonds | 可旋转键数量，是分子柔性的粗略代理；不是构象熵的直接测量。 | Rotatable-bond count, a coarse flexibility proxy rather than a direct conformational-entropy measurement. |
| RingCount | 环数量，是结构复杂性的一个方面，不等于芳香环数量。 | Ring count, a structural measure distinct from aromatic-ring count. |
| AromaticRings | 芳香环数量，可反映芳香结构特征；不单独决定疏水性或溶解度。 | Aromatic-ring count; not a standalone determinant of hydrophobicity or solubility. |
| HeavyAtomCount | 非氢原子数量；与分子量相关但不相同，不同原子质量不同。 | Number of non-hydrogen atoms, related to but distinct from molecular weight. |
| FractionCSP3 | 碳原子中sp³杂化碳所占比例，是饱和/三维结构倾向的一种粗略描述，不是实际3D构象。 | Fraction of carbon atoms that are sp³-hybridised, a structural descriptor rather than an explicit 3D conformation. |
| FormalCharge | 输入分子结构的总形式电荷。不会自动模拟给定pH下的电离平衡，也不能替代pKa信息。 | Total formal charge in the input structure; it does not simulate pH-dependent ionisation or replace pKa information. |

若被问“亲脂性越高是否一定越难溶”，应答：不能脱离具体溶剂和固态性质作单向保证；这些是条件预测的描述符，最终作用由训练出的函数与当前适用范围共同决定。

If asked whether greater lipophilicity always means lower solubility: no universal direction follows without specifying the solvent and solid state. These are descriptors for conditional prediction, not universal physical laws.

## 附录 E · 来源与核对范围

本稿依据当前第12–20页及下列项目记录，旧问答稿只作线索，不覆盖实际配置或冻结结果。所有教学用例均明确标为示意；未编造新实验、权重、独立测试结果或化学机制。

This handbook follows the current slides and the records below. Older preparation notes do not override saved configurations or results. Teaching examples are labelled as such, and no new experiments or mechanistic findings are invented.

| 证据 | 用途 |
|---|---|
| [当前幻灯片](../presentation/index.html#unit-3) | 页码、标题、文字、图注与显示顺序 |
| [图表绘制代码](../presentation/js/charts.js) | 坐标范围、归一化、图例、五点曲线、算例展示精度 |
| [主表CSV](../presentation/assets/evidence/v2-model-comparison.csv) | 十三方法与四项指标 |
| [冻结配对与敏感性结果](../presentation/assets/evidence/paired-results.json) | 分数、区间、种子、固定权重与各折权重 |
| [部署解释结果](../presentation/assets/evidence/deployment-explanations.json) | 四组归因、227/128/665、局部算例与SHAP重构 |
| [实验协议](../presentation/assets/evidence/evaluation-protocol.json) | 探索性、五外层三内层、种子与holdout范围 |
| [部署配置证据](../presentation/assets/evidence/method-implementation.json) | 869/23、0.75/0.25与来源SHA-256 |
| [完整开发集部署元数据](../output/combination_v3/tabpfn_nested/deployment/TabPFN_ExtraTreesBlend_metadata.json) | 实际部署分支参数、内部选权分数 |
| [树实现](../huangyaorong/experimental_v3/tree_models.py) | 原始交互、插补、方差过滤、训练权重与树参数 |
| [TabPFN适配器](../huangyaorong/experimental_tabpfn_v3/adapter.py) | 上下文、v2 checkpoint、不微调、无sample_weight、输出均值 |
| [选权实现](../huangyaorong/run_combination_nested.py) | 网格、母体MAE等价加权与平局规则 |
| [TabPFN嵌套实现](../huangyaorong/run_tabpfn_combination_v3.py) | 候选表示、选参种子、按种子汇总OOF后算指标 |
| [指标实现](../src/metrics.py) | MAE、RMSE、R²与ParentMAE定义 |
| [报告冻结PDF](../presentation/assets/evidence/report-v2.pdf) | §5–7，配对bootstrap图注与SHAP组净归因定义 |

外部概念核对仅采用原始或官方来源：

- [scikit-learn ExtraTreesRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesRegressor.html)：随机树、参数与样本权重。
- [Accurate predictions on small data with a tabular foundation model, Nature 2025](https://www.nature.com/articles/s41586-024-08328-6)：TabPFN预训练与上下文学习。论文的一般benchmark结论不作为本项目分数。
- [SHAP TreeExplainer](https://shap.readthedocs.io/en/latest/generated/shap.TreeExplainer.html)：树解释与背景依赖处理；本项目数值以本地JSON为准。

核对日期2026-12-04。未重新训练模型，未重新计算全量SHAP，未运行独立保留集；手册中的实验结论只限已有记录。

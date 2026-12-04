const SOLAR_NOTES = {
  "opening": {
    "time": "0:25 · Jiayun Song",
    "body": "Good afternoon. We predict solubility for drug parents held out during training. I will introduce the literature and our baseline. Chunsheng will explain the physics-guided SOLAR-H model, Yaorong will explain the ExtraTrees and TabPFN blend, and Haoyang will demonstrate SOLAR Studio."
  },
  "agenda": {
    "time": "0:09 · Jiayun Song",
    "body": "We will start with the baseline, compare two modelling approaches, and finish with the application."
  },
  "unit-1": {
    "time": "0:06 · Jiayun Song",
    "body": "I will start with related work and the baseline."
  },
  "problem": {
    "time": "0:33 · Jiayun Song",
    "body": "ESOL uses a small set of descriptors to estimate aqueous solubility. Vermeire and colleagues combine thermodynamics with machine learning to cover different solvents and temperatures. In our task, the inputs are the two molecular structures and temperature. The output is log base ten molar solubility, and we evaluate on drug parents held out from training."
  },
  "data": {
    "time": "0:39 · Jiayun Song",
    "body": "The dataset contains nineteen hundred and four records, covering forty-nine solvents and one hundred and sixty-one standardised drug parents. The grid shows that more than ninety-two percent of the possible structure and solvent combinations are unmeasured. Sampling is also uneven: the top thirty parents contribute over half the records, while seventy-four parents have only one to five records each. This motivates parent-balanced learning and evaluation."
  },
  "distributions": {
    "time": "0:32 · Jiayun Song",
    "body": "These plots show the observed data. The histogram uses only the development records, while the scatter plot uses the full dataset. Solubility spans more than eight log units. The records also include conflicting measurements under the same nominal conditions. We retain these measurements instead of treating the dataset as perfectly controlled experimental data."
  },
  "protocol": {
    "time": "0:36 · Jiayun Song",
    "body": "RDKit standardises parent identities for grouping. Five outer folds assess generalisation and three inner folds tune the models. Thirty-three parents remain reserved. The basic ExtraTrees model averages randomised tree predictions using twenty-three inputs, including temperature. It reaches a parent MAE of zero point seven four six nine on the development outer folds. Chunsheng will now explain our physics-guided route."
  },
  "unit-2": {
    "time": "0:08 · Chunsheng Yu",
    "body": "I am Chunsheng Yu. I will explain how SOLAR-H models temperature response."
  },
  "solar": {
    "time": "0:44 · Chunsheng Yu",
    "body": "SOLAR-H uses a decomposition inspired by the van ’t Hoff relation. We centre observations within each drug and solvent pair to remove its fixed structural baseline. A weighted ridge regression estimates the temperature response. We subtract the damped temperature term from the target and fit an ExtraTrees model for the remaining structural baseline. Inner validation chooses the gain. The deployed version selects zero, so the explicit temperature term vanishes in that fitted model."
  },
  "solar-ablation": {
    "time": "0:35 · Chunsheng Yu",
    "body": "The ablation tests the importance of temperature shrinkage. Fixing the gain at one raises parent MAE from about zero point seven one six to zero point eight one five. Its paired interval stays above zero. The other ablation intervals cross zero. The clearest finding here is that forcing the full temperature response harms unseen-parent prediction in this experiment."
  },
  "temperature": {
    "time": "0:44 · Chunsheng Yu",
    "body": "Using exactly the same observations, the pooled temperature slope is negative, but the within-pair slope is positive. Pair centring removes fixed differences between drug and solvent combinations. The parent-bootstrap interval for the within-pair slope stays positive. This illustrates how the sampling mix can reverse an overall association. Unmeasured factors that change with temperature may still affect the estimate, so the result remains a conditional association. Yaorong will now introduce our second modelling approach."
  },
  "unit-3": {
    "time": "0:15 · Yaorong Huang",
    "body": "English\nI am Yaorong Huang. I will explain our ExtraTrees–TabPFN method, from pair features and model blending to experimental results.\n\n中文\n我是黄耀荣。接下来介绍 ExtraTrees–TabPFN 方法，包括分子对特征、模型融合与实验结果。"
  },
  "fusion": {
    "time": "0:25 · Yaorong Huang",
    "body": "English\nOur method combines three ideas: pair interactions, parent-balanced training, and prediction blending. Descriptor products and differences describe drug–solvent matching. Inverse-count weights balance parent influence. Inner validation selects the blend; deployment uses 75% ExtraTrees and 25% TabPFN.\n\n中文\n我们的方法结合三个思路：分子对交互、母体平衡训练和预测融合。描述符乘积与差值表示药物和溶剂的匹配关系，记录数倒数权重平衡母体影响。融合比例由内层验证选择，部署采用 75% ExtraTrees 和 25% TabPFN。"
  },
  "ablation": {
    "time": "0:25 · Yaorong Huang",
    "body": "English\nParent MAE falls from 0.7469 for the basic tree to 0.6831 for the internally selected rich-tree procedure, then 0.6668 for the blend. The paired interval lies below zero, supporting the blend's improvement over the basic tree.\n\n中文\n母体等权 MAE 从基础树的 0.7469，降至内层选参的丰富树方案的 0.6831，再降至融合的 0.6668。配对差值区间位于零以下，支持融合相对基础树的改善。"
  },
  "performance": {
    "time": "0:25 · Yaorong Huang",
    "body": "English\nOn this radar, farther out is better. In development nested cross-validation, the blend leads all four point estimates. Its parent MAE is 0.6668, a 10.73% reduction against the basic tree.\n\n中文\n雷达图越靠外越好。在开发集嵌套交叉验证中，融合模型的四项点估计均领先，母体等权 MAE 为 0.6668，相对基础树降低 10.73%。"
  },
  "sensitivity": {
    "time": "0:25 · Yaorong Huang",
    "body": "English\nIntermediate fixed blends achieve lower error than either branch alone. The dashed line shows fold-specific weight selection. Results vary little across three training seeds on the fixed split, while the selected weights vary across folds.\n\n中文\n中间的固定融合权重取得了比单分支更低的误差，虚线展示各折分别选权的结果。固定划分下，三个训练种子的结果变化较小，而各折选出的权重有所不同。"
  },
  "interpretation": {
    "time": "0:25 · Yaorong Huang",
    "body": "English\nTreeSHAP shows which feature groups drive the deployed tree's predictions. Drug descriptors and pair interactions have the largest group attributions, highlighting the model's reliance on molecular structure and pair features.\n\n中文\nTreeSHAP 展示了哪些特征组主要推动部署树模型的预测。药物描述符与分子对交互具有最大的组归因值，体现了模型对分子结构和配对特征的依赖。"
  },
  "calibration": {
    "time": "0:30 · Yaorong Huang",
    "body": "English\nThese two fitted development examples illustrate the blend in action. TabPFN moves the erythritol prediction downward and the Dane salt prediction upward, bringing both closer to the observations than the tree alone. Haoyang will now demonstrate the system.\n\n中文\n这两个开发集拟合案例展示了融合如何调整预测。TabPFN 使赤藓糖醇的预测向下、Dane 盐的预测向上，两例都比单独的树预测更接近实测。下面请 Haoyang 演示系统。"
  },
  "unit-4": {
    "time": "0:09 · Haoyang He",
    "body": "I am Haoyang He. I will show how we deploy and check the predictions."
  },
  "studio": {
    "time": "2:25 · Haoyang He (includes 1:59 video)",
    "body": "FastAPI validates the inputs, loads the model and sends its predictions to the browser. The recording shows single prediction, model comparison, solvent screening and batch CSV. Its first example predicts lovastatin in acetone at twenty-five degrees. I will pause the narration during playback.\n\nPlay the full recording from 0:00. Pause the narration during playback."
  },
  "application-check": {
    "time": "0:35 · Haoyang He",
    "body": "The saved interface checks show agreement between API and offline predictions. Curve and single-point outputs also agree within a small numerical tolerance. The timing dots are five sequential warm requests on the recorded MPS device, averaging about one point seven seconds. They describe that hardware and setup; they do not guarantee the same speed on every computer."
  },
  "error-bands": {
    "time": "0:28 · Haoyang He",
    "body": "We also checked where predictions are least reliable. In this radar, closer to the centre is better. The blend overpredicts the lowest-solubility band by about two point two five log units on average across twenty-three records. Crystal form and lattice energy are missing from the inputs."
  },
  "conclusion": {
    "time": "0:27 · Haoyang He",
    "body": "To conclude, parent-disjoint evaluation makes the prediction task meaningful. Rich interactions, parent weighting and heterogeneous fusion improve the reported development results. The application makes those predictions accessible, while the error analysis identifies clear limits. The next priorities are solid-state information and controlled external validation."
  },
  "thanks": {
    "time": "0:03 · Haoyang He",
    "body": "Thank you for listening."
  },
  "branch-models": {
    "time": "0:30 · Yaorong Huang",
    "body": "English\nThe two branches learn differently. ExtraTrees averages randomised trees, while TabPFN predicts using a pretrained model and labelled training examples as context. Our deployment uses 869 initial tree features and 23 TabPFN features, with parent-balanced weights for tree training.\n\n中文\n两个分支采用不同的学习方式：ExtraTrees 对随机化回归树取平均，TabPFN 则利用预训练模型和带标签的训练上下文进行预测。部署模型的树分支从 869 维特征开始，TabPFN 使用 23 维特征，树训练采用母体平衡权重。"
  },
  "blend-selection": {
    "time": "0:25 · Yaorong Huang",
    "body": "English\nWe first align inner out-of-fold predictions, then select the weight that minimises parent-equal MAE. After refitting both branches, we evaluate on the outer folds. Deployment repeats this selection on the full development set.\n\n中文\n我们先对齐内层折外预测，再选择使母体等权 MAE 最小的融合权重。重新拟合两个分支后，进行外层评价。部署时，在完整开发集上重复这一选择过程。"
  }
};

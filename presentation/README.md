# COMP6133 HTML 汇报

26 页，四名成员的汇报次序保持不变。原有 24 页正文、图表和完整 SOLAR Studio 双语视频均保留；在 Huang Yaorong 的方法概览之后补充双分支机制与融合选权两页。全套采用统一的投影排版，减少重复的视觉强调。[本次设计与分工说明](notes/design-review-20261204.md)。旧发言稿保留作参考，未据其压缩方法内容或重新估算时长。

## 云端与 Pages 部署

与大数据课程项目相同，采用「静态首页指路 + 云端应用服务」的分工：

- [项目首页](https://yaoronghuang.top/MPU-ML-Project3-Drug-Solubility-Prediction/)（`website/index.html`）部署在 GitHub Pages 根路径，提供课程汇报、SOLAR Studio 和仓库三个入口。
- [云端汇报页](http://159.75.68.253:8502/presentation/) 与 [SOLAR Studio](http://159.75.68.253:8502/?app=studio) 由服务器上的 `solar-studio` 服务提供，包括图表、视频、PDF 和独立讲稿窗口。
- 云端端口根地址 <http://159.75.68.253:8502/> 是选择页：汇报在 `/presentation/`（同一标签页），Studio 在 `/?app=studio` 以**新标签页**打开，选择页标签保留；`/portal/` 可随时回到选择页。
- 推送 `website/**` 或 `presentation/**` 到 `main` 后，[Pages 工作流](../.github/workflows/publish-presentation.yml) 自动重新发布首页与汇报页。

云端静态文件需要手动同步，完整 `presentation/` 目录（含 `notes/`）缺一不可：

```sh
uv run --frozen python -X utf8 scripts/package_presentation_deploy.py
```

生成 `output/cloud_presentation_<日期>/solar-presentation.tar.gz`（顶层为 `presentation/`）与 `部署说明.md`，按说明在腾讯云控制台登录服务器，备份后解压到部署根目录即可；纯静态更新无需重启服务。

## 打开与汇报

Huang Yaorong 当前主讲稿是[精简中英对照 TXT](notes/YaorongHuang-script-bilingual.txt)，覆盖第12–20页；按 N 打开的备注窗口已同步此稿。此前约900词的完整稿保留在 `Q&A/` 作为讲解参考。

双击 `index.html`。左右方向键或空格翻页，F 全屏，N 打开独立备注窗口。投影时仅共享幻灯片标签页。

- [英文逐字稿与逐页时间](notes/speaker-notes-en.md)：只讲每页重点，不逐项朗读所有图表标签。
- [中文排练提示](notes/speaker-notes-zh.md)：保留旧稿，页码尚未跟随本次新增方法页更新。
- [完整 PDF](Drug-Solubility-Presentation-v2.pdf)：与当前 HTML 一致的 26 页。
- 第 22 页可播放完整 **1:59** 视频。

模型四项指标合并为一张雷达图，分层误差使用双模型雷达图，模型改进用折线点图。重复的单指标页、总体流程页、单独长尾页和温度端点页已移除。SHAP 保留适合直接比较量级的条形图。

雷达图和其他数值图均为离线 HTML/SVG。悬停读数、点击固定，Tab 聚焦后用方向键浏览数据点，Esc 清除。所有模型和数据组始终显示，不使用下拉菜单或隐藏图例替换内容。浏览器 Print PDF 按一页一张幻灯片导出全部 26 页。

鼠标指针换成项目自己的标志：一颗药物粒子（琥珀色）、一滴溶剂（青绿色）和一滴溶质液滴，提示模型预测的是“溶质在溶剂里溶多少”，点击点落在中心粒子上。源图在 `presentation/assets/cursors/solar-mark.svg`，样式表 `presentation/css/style.css` 末尾以内嵌的 Windows `.cur`（32 像素、含尺寸与热点）装载，不额外请求文件。Chrome 与 Safari 直接用它渲染；Firefox 不解码这种格式，退回系统指针。

## 打开实际系统

GitHub Pages 顶部的 **Web UI 在线推理 ↗** 和视频页的 **Open Online SOLAR Studio ↗** 均在新标签页打开 [SOLAR Studio 在线推理](http://159.75.68.253:8502/)。

`presentation/` 与 `hehaoyang/`、`models/` 保持同级，应用代码位于 `hehaoyang/webapp/`。已准备项目 Python 环境后，可双击 `Start-Presentation.bat`，或从项目根目录运行：

```sh
uv sync --frozen
uv run --frozen python -X utf8 presentation/launch.py
```

启动器打开 `http://127.0.0.1:8502/presentation/`。保持服务运行，在视频页点击 Open Local SOLAR Studio 打开真实系统。课堂时间预算以附带的完整视频为准。

## 数值与来源

[来源映射](notes/source-map.md) 列出每页幻灯片对应的最终报告章节、结果文件与 `output/revision_v2/manifest.json` 中的数值。

- 模型雷达：全部 13 种方案确定归一化边界，展示基础树、SOLAR-H、丰富树、TabPFN 和主融合。误差轴反转，越外越优，1 表示这组基准中最优的观测值。
- 分层误差雷达：直接绘制原始 row MAE，越内越优；侧表同时提供两个模型的全部四段数值。
- 融合相对基础树的母体 MAE 降低 10.73%，丰富树相对基础树降低 8.54%。
- 所有主指标来自开发集母体分组外层验证；完整数值见 `assets/evidence/v2-model-comparison.csv`。方法分支配置见 `assets/evidence/method-implementation.json`。

数值输入与 SHA-256 记录在 `js/chart-data.js`。如来源更新，在项目根目录重新生成：

```sh
python presentation/tools/build_chart_data.py
```

基准提交：`d36f1678970a3806277f0e8b192ccfa153eba3c0`。

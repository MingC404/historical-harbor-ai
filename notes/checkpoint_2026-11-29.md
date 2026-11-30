# Checkpoint — 2026-11-29

## 保存状态

- 未 stage、commit 或 push；开始时读取了 git status，保留了之前的网页、点表、来源与实验修改。
- 本轮只准备标注、训练程序与整理文件；未重新配准、运行 LOOCV、训练 U-Net 或拟合基线。
- 标注包：`data/annotations/narrows_v1/`。原图 10583×7546，原始像素裁切，无损 PNG，不使用现代岸线标签。
- 4 个完整区域，train/validation/test = 2/1/1；实际最小集合间隔 332 像素（要求至少 256）。冻结区域后切片，18/9/9 张 256×256，小图不视为独立空间样本。
- 4 张 region mask 及所有 tile mask 目前全为 **255**；已标注 water/land 像素均为零。JSON 多边形为空、reviewed=false。不是完成的人工标注或训练数据集。
- `readiness.json` 当前 ready=false；没有 loss、IoU、预测、权重或虚构示例结果。

## 下一步

1. 看 `region_contact_sheet.png`，按 `notes/annotation_guide_zh.md` 在 Labelme 打开 `annotations/R01_train.json`。
2. 画 water、land、ignore 多边形并保存 JSON，人工复核后再标 reviewed，执行 `scripts/convert_labelme_masks.py`。
3. 不修改现有空间划分；扩展时创建 v2 包。标注完整空间区域，再从它生成 tiles。
4. 执行 `python scripts/export_annotation_bundle.py`，上传 `.cache/narrows_colab_checkpoint.zip` 到 Colab notebook。当前包约 10.9 MiB，不含 raw、tiles、环境、密钥或权重；Colab 会从区域 PNG 和 JSON 重建 tiles。
5. `notebooks/waterland_pilot_colab.ipynb` 默认 `RUN_TRAINING=False`。只有准备好人工标签且明确开启后才训练。测试集不参与基线选参或 U-Net checkpoint 选择。
6. 真正完成训练后保留配置、日志、验证选择、独立测试指标和原区域预测/错误图，用 importer 接入现有网页分析槽。测试区域结果与全 Narrows 预测分开说明。

## 检查与限制

- 8 项关键单元检查通过：255 默认值、ignore 覆盖、ignore 排除 IoU、无标签不打满分、空间隔离、图像/标签完整性和训练前拦截。
- 新 Python 代码通过静态名称检查；notebook 通过 schema 和代码语法检查，所有执行计数为空、无输出。
- 本地没有 PyTorch，未实例化或运行 U-Net；没有声称完成张量前向或 GPU 训练验证。第一次 Colab 实际运行仍需检查环境和显存。
- 网页检查通过：8 个章节和固定舞台可加载，当前图片无失败请求，无浏览器异常，模型结果仍 Pending。
- .gitignore 检查及提交候选扫描未发现原始扫描、权重、环境或私钥特征。没有暂存文件。模式扫描不是完整的安全审计；提交前仍应阅读自己的 staged diff。

## 整理范围

- 保持 `data/ scripts/ notebooks/ notes/ docs/` 结构，新增 `tests/` 和两份用途分离的 requirements。
- 不移动旧网页资产、原始扫描、点表、既有分析输出或旧 PowerShell 素材，因此不破坏既有路径。
- 保留手工 JSON、region PNG/mask、来源、manifest、点表、诊断、参考报告和网页实际使用的资产。
- 忽略 raw、环境/密钥、模型权重、重建 tiles、瓦片缓存、下载碎片、可重建的大 locator PNG。
- 删除了 18 个临时 Edge profile 与 14 个缓存 patch/planning 文件；QA 截图/报告保留在忽略的 `.cache/`。本轮数据目录中未发现明确失败下载残件，不删除用途不明文件。
- 大的原始资料与可再生成 PNG 仅在 Git 中忽略，磁盘保留；没有为清理重跑任何研究分析。

## 建议纳入你的 commit

- `.gitignore`, `README.md`, `package.json`, `requirements-annotation.txt`, `requirements-colab.txt`。
- `scripts/`, `notebooks/`, `tests/`, `notes/`, `docs/`（包括网页实际使用的资产与默认 Pending 的 `unet-results.js`）。
- `data/annotations/narrows_v1/`，但排除自动忽略的 `tiles/` 和 ZIP；保存区域 PNG、JSON、mask、overview、manifest、tiles.csv、readiness 和 split 说明。
- 之前尚未提交的 `data/narrows*.csv`, `data/diagnostics/`, `data/reference/`、重要 review/previews 及已有来源记录；遵守 .gitignore 对缓存与大派生文件的排除。
- `data/experiments/waterland/README.md`；今晚没有真实训练结果。今后保存日志、指标和重要图，但不提交权重。

建议 message：

```text
Save harbor story and annotation/Colab preparation checkpoint
```

提交前自己运行 `git status --short`、`git diff --cached --stat`，确认选择范围。这份 checkpoint 没有替你暂存或提交任何内容。

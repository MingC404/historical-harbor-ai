# historical-harbor-ai

Finding a Lost Fort — MUSA 6950 AI for Urban Sustainability final project.
以 1845 年纽约港海图研究 Fort Lafayette 和水陆变化。

## 今晚的 checkpoint

**已完成**：英文 scrollytelling；已有四对近似对应点与 affine / LOOCV 输出；原始像素空间的水陆标注试验包；Labelme 多边形转 mask 程序；未执行的 Colab notebook 和训练／评价／网页结果接入程序。

**尚未完成**：人工水陆标签和复核、基线与 U-Net 训练、真实 IoU／loss／测试预测、岸线差异量化及堡垒真实位置验证。现在所有标注 mask 都是 **255**，不是水面；网页模型结果继续 Pending。

## 明天从这里开始标注

先打开 [区域联系图](data/annotations/narrows_v1/region_contact_sheet.png)，然后按[中文标注指南](notes/annotation_guide_zh.md)打开第一个 `R01_train` JSON：

```powershell
python -m pip install -r requirements-annotation.txt
labelme data/annotations/narrows_v1/annotations/R01_train.json --labels water,land,ignore --flags reviewed
```

使用独立 Python 3.12+ 标注环境。画 `water` / `land` / `ignore` 多边形，保存并复核后转换：

```powershell
python scripts/convert_labelme_masks.py --review R01_train
```

只在确实人工检查后标记 reviewed。包位于 [`data/annotations/narrows_v1/`](data/annotations/narrows_v1/README.md)：4 个 768×768 完整空间区域，train/validation/test = **2/1/1 区域**，预留至少 256 原图像素间隔，再切成 **18/9/9 张 256×256** 图片；实际最小集合间隔 332 像素。切片数量不等于独立样本数量。区域 PNG 无损、未配准，标签不使用现代岸线；未画区域始终为 255。冻结划分在 `regions.json`；扩展时建立新版本，不重新随机分配现有 tiles。

## Colab

Notebook：[`notebooks/waterland_pilot_colab.ipynb`](notebooks/waterland_pilot_colab.ipynb)。

```powershell
python scripts/export_annotation_bundle.py
```

用 Colab 的 **Upload notebook** 打开该 notebook，再按首段步骤上传生成的 `.cache/narrows_colab_checkpoint.zip`。每次修改标签后先转换、重新导出 ZIP。Notebook 会重新生成 tiles、检查图像/标签、显示叠加预览。**`RUN_TRAINING=False` 是默认值**；标签未就绪会停止，不产生假标签或指标。今夜没有运行训练。

准备的程序包含小型 U-Net、训练拟合/验证选参的 RGB logistic 基线、validation 选 checkpoint、最终独立测试和原区域预测/错误图。所有 loss/IoU 忽略 255，测试集不用于调参。训练环境依赖在 `requirements-colab.txt`，真实运行记录实际版本。

真实结果完成后才可运行：

```powershell
python scripts/import_waterland_results.py --run data/experiments/waterland/run_001
```

它接入已有三组网页分析槽位。测试区域输出不等于全 Narrows 分割图；接入后仍需检查叙事和范围图注。保留训练日志、指标、人工 JSON 与说明；权重留在本地／Drive，不提交 Git。

## 网页预览

[`docs/`](docs/README.md) 为无依赖 HTML/CSS/JavaScript，可用于 GitHub Pages。

```powershell
npm run build
npm run check
npm run preview
```

打开 **http://127.0.0.1:5173/**。也可直接打开 `docs/index.html`。build 只打包已有网页素材，不执行研究配准、LOOCV 或训练。

## 文件与提交范围

- `data/`：来源记录、点表、已有诊断、原始像素标注包；`raw/` 不纳入 Git。
- `scripts/`：网页、标注转换、数据检查、训练和结果接入代码。
- `notebooks/`：未执行的 Colab notebook。
- `notes/`：研究依据、标注指南及 checkpoint 说明。
- `docs/`：静态网页和网页实际使用的本地资产。
- `tests/`：ignore、空间划分、转换和未标注拦截的关键检查。

`.gitignore` 排除原始大扫描、tiles 缓存、下载碎片、环境、密钥、模型权重和可再生成的大图；保留人工 JSON、区域 PNG/mask、manifest、点表、实验日志/结果和网页资产。没有自动 stage、commit 或 push。

检查记录与建议提交范围见 [`notes/checkpoint_2026-11-29.md`](notes/checkpoint_2026-11-29.md)。

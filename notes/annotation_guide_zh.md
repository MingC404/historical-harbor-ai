# 水陆标注：今晚先完成一个小区域

本包只使用 LOC 1845 原图的原始像素，不依赖配准，也不参考现代岸线造标签。
先看 `data/annotations/narrows_v1/region_contact_sheet.png`，第一个区域是 `R01_train`。

## 打开与描绘

1. 在独立的本地 Python 环境中安装 `requirements-annotation.txt`（Labelme 7 需要 Python 3.12+）。本轮没有替你安装或启动 GUI。
   ```powershell
   python -m pip install -r requirements-annotation.txt
   labelme data/annotations/narrows_v1/annotations/R01_train.json --labels water,land,ignore --flags reviewed
   ```
   也可以启动 Labelme 后用 **Open** 打开这个 JSON。它会读取相邻 `regions/R01_train.png`。不要另开现代图，不需要操作 GCP。
2. 用 **Create Polygons** 沿历史图的水陆边界逐点描绘，闭合后标签只写 `water`、`land` 或 `ignore`。可以放大、移动、修改顶点。不要只圈陆地并把其余背景默认成水；水面也需要明确多边形。
3. `Ctrl+S` 保存回同一个 `annotations/R01_train.json`。保留 JSON 源文件、相对图片路径和区域 PNG；不要把 JSON 另存为 tiles 内的文件。当前 Labelme 默认不嵌入图像数据；不要启用 `--with-image-data`。以后重新打开 JSON 就能修改多边形。
4. 完整检查这个区域后，才勾选 `reviewed` 图像标志，或在下面转换命令中明确加 `--review R01_train`。未检查的区域保持 false。编辑已复核的区域时，先取消该标志，完成复核后再勾选。

## 标签规则

| 值 | 名称 | 使用方式 |
|---|---|---|
| 0 | water | 有把握的历史水面；其中的文字、水深数字仍按水面处理 |
| 1 | land | 有把握的历史陆地；陆上的文字、道路和建筑符号按陆地处理 |
| 255 | ignore / unlabelled | 未画区域、无法判断的岸线带/符号、图外或图框区域 |

- 初始 mask 全部是 **255**，不是背景水面。不要改成全 0。
- 浅滩点纹、水深数字、沙泥底注记不能直接当作陆地。潮滩、湿地、岛屿符号无法确定时允许 ignore；不要从现代岸线补答案。
- 可以先画大块 land/water，再画孔洞或小水道。**后画的多边形覆盖先画的**；最后画 ignore 可保留岸线不确定带。
- 同一条边界尽量采用一致判断尺度；不追每个印刷墨点。记录有疑问的位置，宁可 ignore，不强行补齐。

## 转换、检查与继续

```powershell
# 只在人工检查完成后使用 --review；没完成就去掉这个参数
python scripts/convert_labelme_masks.py --review R01_train
```

转换会保留 JSON，将区域 mask 和小图 mask 更新为单通道、无损 PNG，取值只有 0/1/255；覆盖不到的像素仍是 255。不要用其他工具默认的 background=0 导出器替代这个脚本。

检查 `readiness.json`：今晚其他区域仍未标注，因此 `ready: false` 是正确结果，不要为了通过检查而填假标签。Colab 的数据检查单元提供图像/标签叠加预览。继续依次处理 R02_train、R03_validation、R04_test，复核后再转换。

划分已固定：2 train / 1 validation / 1 test 区域；每区 768×768，切成 9 张 256×256，共 36 张。跨集合边缘最小间隔为 **332 原图像素**，至少满足约定的 256。它们只有 4 个空间区域，并非 36 个独立样本；同一海图上的测试也不能代表跨地图泛化。不要按小图随机重新分组。扩展时另建 v2 包，保留 v1 的划分和结果。

准备上传 Colab 的小包：

```powershell
python scripts/export_annotation_bundle.py
```

生成 `.cache/narrows_colab_checkpoint.zip`。每次更新标注后先转换，再重新打包；ZIP 和 tiles 可再生成，不需要提交。标注 JSON、区域 PNG、mask、manifest、划分和重要说明需要保存。

工具说明：[Labelme 官方仓库](https://github.com/wkentaro/labelme)；转换只读公开的 JSON 格式，不依赖其内部 Python API。网页分割结果仍为 Pending，不会因准备标注包而变成已完成。

工具参考：[Labelme 官方项目](https://github.com/wkentaro/labelme)；本指南使用其公开的 CLI/JSON 接口，不调用私有模块，也不启用 AI 自动标注。

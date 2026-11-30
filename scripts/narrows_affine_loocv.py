"""Fixed-coordinate exploratory affine LOOCV; no raster georeferencing or editing."""
from pathlib import Path
import csv
import hashlib
import json
import math
import sys
import itertools

import numpy as np
from pyproj import CRS, Transformer, Geod
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/narrows_trial_points.csv"
RAW = ROOT / "data/raw/loc_2004629241_ct001258.jp2"
OUT = ROOT / "data/diagnostics/affine_loocv"
FORT_PIXEL = np.array([3515.0, 2485.0])  # existing notes/narrows_audit.md
GEO = Geod(ellps="WGS84")
TO_LOCAL = Transformer.from_crs(3857, 32618, always_xy=True)
TO_GEO = Transformer.from_crs(32618, 4326, always_xy=True)
FROM_WEB = Transformer.from_crs(3857, 4326, always_xy=True)
TO_WEB = Transformer.from_crs(32618, 3857, always_xy=True)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_csv(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def geometry(p):
    a, b, c = p
    cross = float(np.linalg.det(np.vstack([b - a, c - a])))
    edges = np.array([np.linalg.norm(b-c), np.linalg.norm(a-c), np.linalg.norm(a-b)])
    area = abs(cross) / 2
    noncollinear = abs(cross) > 1e-12 * float(max(edges) ** 2)
    angles = []
    for i in range(3):
        e, f, g = edges[i], edges[(i+1) % 3], edges[(i+2) % 3]
        angles.append(math.degrees(math.acos(np.clip((f*f+g*g-e*e)/(2*f*g), -1, 1))))
    center = p.mean(axis=0)
    radius = float(np.sqrt(np.mean(np.sum((p-center)**2, axis=1))))
    design = np.column_stack([np.ones(3), (p-center)/radius])
    sv = np.linalg.svd(design, compute_uv=False)
    cond = float(sv[0] / sv[-1])
    quality = float(4 * math.sqrt(3) * area / np.sum(edges**2))
    # Declared screening rules, not a claim of a universal accuracy threshold.
    if not noncollinear:
        status = "degenerate"
    elif min(angles) < 5 or cond > 30 or quality < .05:
        status = "unstable"
    elif min(angles) < 10 or cond > 15 or quality < .15:
        status = "caution"
    else:
        status = "acceptable_geometry_only"
    return dict(noncollinear=noncollinear, area=area, min_angle_deg=min(angles),
                normalized_design_condition=cond, triangle_quality=quality,
                longest_shortest_edge_ratio=float(max(edges)/min(edges)), status=status)


def fit(p, t):
    center = p.mean(axis=0)
    scale = float(np.sqrt(np.mean(np.sum((p-center)**2, axis=1))))
    d = np.column_stack([np.ones(len(p)), (p-center)/scale])
    b, _, rank, sv = np.linalg.lstsq(d, t, rcond=None)
    if rank != 3:
        raise ValueError("Rank-deficient source points; affine parameters not identifiable")
    raw = np.vstack([b[0] - center @ b[1:] / scale, b[1:] / scale])
    # raw rows: intercept, pixel x coefficient, pixel y coefficient.
    pred = lambda points: np.column_stack([np.ones(len(np.atleast_2d(points))), np.atleast_2d(points)]) @ raw
    assert np.allclose(pred(p), d @ b, atol=1e-7, rtol=0)
    return raw, pred, float(sv[0]/sv[-1])


def ll(p):
    return np.array(TO_GEO.transform(float(p[0]), float(p[1])))


def distance(a, b):
    lon1, lat1 = ll(a)
    lon2, lat2 = ll(b)
    az, _, meters = GEO.inv(lon1, lat1, lon2, lat2)
    return float(meters), float(az % 360)


def direction(az):
    return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][int((az+22.5)//45) % 8]


def position_fields(prefix, p):
    lon, lat = ll(p)
    wx, wy = TO_WEB.transform(*p)
    return {prefix+"e_32618": float(p[0]), prefix+"n_32618": float(p[1]),
            prefix+"lon_4326": float(lon), prefix+"lat_4326": float(lat),
            prefix+"x_3857": float(wx), prefix+"y_3857": float(wy)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    start_hash = {"input_csv": sha(INPUT), "raw_jp2": sha(RAW)}
    with INPUT.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 4 or len({r["id"] for r in rows}) != 4:
        raise ValueError("Exactly four uniquely identified fixed point pairs required")
    assert all(r["target_crs"] == "EPSG:3857" for r in rows)
    ids = [r["id"] for r in rows]
    source = np.array([[float(r["source_pixel_x"]), float(r["source_pixel_y"])] for r in rows])
    web = np.array([[float(r["target_x_3857"]), float(r["target_y_3857"])] for r in rows])
    target = np.column_stack(TO_LOCAL.transform(web[:, 0], web[:, 1]))
    roundtrip = np.column_stack(TO_WEB.transform(target[:, 0], target[:, 1]))
    assert np.max(np.abs(roundtrip-web)) < 1e-6, "Projection roundtrip failed"
    # The 3857 columns, not separately rounded longitude/latitude, are authoritative.
    inputs = []
    for r, s, w, t in zip(rows, source, web, target):
        lon, lat = FROM_WEB.transform(*w)
        _, _, discrepancy = GEO.inv(lon, lat, float(r["target_lon"]), float(r["target_lat"]))
        inputs.append(dict(id=r["id"], original_role=r["role"], pixel_x=s[0], pixel_y=s[1],
                           target_x_3857=w[0], target_y_3857=w[1], **position_fields("converted_", t),
                           provided_rounded_lonlat_difference_m=abs(float(discrepancy))))
    write_csv("fixed_inputs.csv", inputs)
    folds, geometries, forts, coefficients = [], [], [], []
    models, fort_positions, train_labels = [], [], []
    for hold in range(4):
        train = [i for i in range(4) if i != hold]
        sg, tg = geometry(source[train]), geometry(target[train])
        joint = "unstable" if any(g["status"] in ("degenerate", "unstable") for g in (sg, tg)) else (
            "caution" if any(g["status"] == "caution" for g in (sg, tg)) else "acceptable_geometry_only")
        geometries.append(dict(held_out=ids[hold], training_ids="|".join(ids[i] for i in train),
                               **{"source_"+k:v for k,v in sg.items()},
                               **{"target_"+k:v for k,v in tg.items()}, joint_status=joint))
        raw, predict, cond = fit(source[train], target[train])
        pred = predict(source[hold])[0]
        err = pred-target[hold]  # observed reference -> prediction
        ground, az = distance(target[hold], pred)
        bary = np.linalg.solve(np.vstack([np.ones(3), source[train].T]), np.r_[1, source[hold]])
        amplification = float(np.linalg.norm(bary))
        train_error = np.linalg.norm(predict(source[train])-target[train], axis=1)
        assert max(train_error) < 1e-6, "Three-point interpolation failed numerical check"
        direct = np.linalg.solve(np.column_stack([np.ones(3),source[train]]),target[train])
        assert np.max(np.abs(np.r_[1, source[hold]] @ direct - pred)) < 1e-6
        folds.append(dict(held_out=ids[hold], training_ids="|".join(ids[i] for i in train),
                          geometry_status=joint, **position_fields("observed_", target[hold]),
                          **position_fields("predicted_", pred),
                          error_e_grid_m=float(err[0]), error_n_grid_m=float(err[1]),
                          error_direction=direction(az), bearing_observed_to_predicted_deg=az,
                          error_ground_geodesic_m=ground,
                          error_utm_grid_m=float(np.linalg.norm(err)),
                          held_out_inside_source_triangle=bool(min(bary) >= -1e-10),
                          barycentric_weights="|".join(f"{v:.12g}" for v in bary),
                          barycentric_l2_amplification=amplification,
                          maximum_training_residual_grid_m=float(max(train_error))))
        fp = predict(FORT_PIXEL)[0]
        f_bary = np.linalg.solve(np.vstack([np.ones(3), source[train].T]), np.r_[1, FORT_PIXEL])
        forts.append(dict(model="leave_out_"+ids[hold], pixel_x=FORT_PIXEL[0], pixel_y=FORT_PIXEL[1],
                          geometry_status=joint, **position_fields("predicted_", fp),
                          inside_training_source_triangle=bool(min(f_bary) >= -1e-10),
                          barycentric_l2_amplification=float(np.linalg.norm(f_bary))))
        for output, col in [("E_32618", 0), ("N_32618", 1)]:
            coefficients.append(dict(model="leave_out_"+ids[hold], output=output,
                                     intercept=raw[0,col], coefficient_pixel_x=raw[1,col],
                                     coefficient_pixel_y_down=raw[2,col],
                                     normalized_design_condition=cond))
        models.append((predict, hold)); fort_positions.append(fp);train_labels.append(ids[hold])
    full_raw, full_predict, full_cond = fit(source, target)
    # Independent PRESS identity checks all four leave-one-out predictions.
    centered = source-source.mean(axis=0)
    d4 = np.column_stack([np.ones(4), centered / np.sqrt(np.mean(np.sum(centered**2,axis=1)))])
    hat = d4 @ np.linalg.pinv(d4)
    full_res = full_predict(source)-target
    assert np.max(np.abs(d4.T @ full_res)) < 1e-5, "Least-squares residuals not orthogonal"
    for i, (predict, hold) in enumerate(models):
        press_prediction = target[hold] + full_res[hold]/(1-hat[hold,hold])
        assert np.max(np.abs(press_prediction-predict(source[hold])[0])) < 1e-5, "PRESS validation failed"
    full_fp = full_predict(FORT_PIXEL)[0]
    forts.append(dict(model="all_4_least_squares", pixel_x=FORT_PIXEL[0], pixel_y=FORT_PIXEL[1],
                      geometry_status="see_training_geometry_table", **position_fields("predicted_", full_fp),
                      inside_training_source_triangle="not_applicable_four_points", barycentric_l2_amplification=""))
    for output, col in [("E_32618", 0), ("N_32618", 1)]:
        coefficients.append(dict(model="all_4_least_squares", output=output,
                                 intercept=full_raw[0,col], coefficient_pixel_x=full_raw[1,col],
                                 coefficient_pixel_y_down=full_raw[2,col], normalized_design_condition=full_cond))
    full_residuals = []
    for id_, s, obs, pred in zip(ids, source, target, full_predict(source)):
        ground, az = distance(obs, pred)
        full_residuals.append(dict(id=id_, pixel_x=s[0], pixel_y=s[1],
                                  **position_fields("observed_", obs), **position_fields("fitted_", pred),
                                  residual_e_grid_m=float(pred[0]-obs[0]), residual_n_grid_m=float(pred[1]-obs[1]),
                                  residual_ground_geodesic_m=ground, direction=direction(az),
                                  bearing_observed_to_fitted_deg=az, use="training_residual_not_validation"))
    pairwise = []
    for i,j in itertools.combinations(range(4),2):
        d, az = distance(fort_positions[i], fort_positions[j])
        pairwise.append(dict(model_a="leave_out_"+ids[i], model_b="leave_out_"+ids[j],
                             separation_ground_geodesic_m=d, bearing_a_to_b_deg=az))
    for i,f in enumerate(forts[:4]):
        f["distance_to_all4_prediction_ground_m"] = distance(fort_positions[i], full_fp)[0]
    forts[-1]["distance_to_all4_prediction_ground_m"] = 0.0
    for name, data in [("loocv.csv",folds),("triangle_geometry.csv",geometries),
                       ("fort_lafayette_predictions.csv",forts),("fort_pairwise_separation.csv",pairwise),
                       ("affine_coefficients.csv",coefficients),("all4_training_residuals.csv",full_residuals)]:
        write_csv(name,data)
    errors=np.array([f["error_ground_geodesic_m"] for f in folds])
    summary=dict(input_sha256=start_hash, python=sys.version, numpy=np.__version__,
                 target_fit_crs=CRS.from_epsg(32618).to_string(), target_fit_wkt=CRS.from_epsg(32618).to_wkt(),
                 authoritative_input_target_columns=["target_x_3857","target_y_3857"],
                 source_convention="CSV pixel indices refer to pixel centers: (0,0) center of top-left pixel; y down. No flip or +0.5 applied. Edge coordinates would be (u+0.5,v+0.5), not used.",
                 equation="E=b0+b1*u+b2*v; N=c0+c1*u+c2*v; affine_coefficients.csv stores these raw-index coefficients",
                 projection="WGS84 / UTM zone 18N EPSG:32618; always_xy; residual directions additionally reported as WGS84 geodesic bearings",
                 distance_method="pyproj.Geod WGS84 inverse: observed reference -> predicted position. EPSG:3857 coordinate differences never used as ground metres.",
                 geometry_thresholds={"noncollinear":"abs(double_area)>1e-12*max_edge^2", "unstable":"min_angle<5deg OR centered isotropic-normalized design condition>30 OR triangle_quality<0.05", "caution":"min_angle<10deg OR condition>15 OR quality<0.15", "quality":"4*sqrt(3)*area/sum(edge^2), 1 equilateral", "note":"Predeclared diagnostic heuristics, not accuracy certification; no points removed."},
                 fort_pixel=FORT_PIXEL.tolist(), fort_pixel_basis="Existing notes/narrows_audit.md symbol representative (3515,2485); held identical in all 5 models; not surveyed; no modern truth coordinate",
                 loocv_rmse_ground_m=float(np.sqrt(np.mean(errors**2))), loocv_mae_ground_m=float(np.mean(errors)),
                 loocv_max_ground_m=float(max(errors)),
                 fort_max_pairwise_ground_m=max(p["separation_ground_geodesic_m"] for p in pairwise),
                 all4_training_rmse_ground_m=float(np.sqrt(np.mean([r["residual_ground_geodesic_m"]**2 for r in full_residuals]))),
                 all4_normalized_design_condition=full_cond,
                 numerical_validation=["3857 -> UTM18N -> 3857 roundtrip < 1e-6 grid m", "Every 3-point training residual < 1e-6 grid m", "Normalized-SVD fits agree with direct 3x3 solve < 1e-6 grid m", "All 4 LOO predictions agree with independent PRESS identity < 1e-5 grid m", "All-4 least-squares residuals orthogonal to design < 1e-5", "Input CSV and raw JP2 hashes unchanged"],
                 interpretation="Cross-validation of four approximate correspondences, NOT independent surveyed accuracy. K02 participates in 3 CV training folds and full fit; no extra independent check remains. Do not select a best fold. Full fit is an unweighted four-point least-squares solution, not averaged CV coefficients.")
    assert sha(INPUT)==start_hash["input_csv"] and sha(RAW)==start_hash["raw_jp2"]
    summary["unchanged_after_run"] = True
    (OUT/"run_metadata.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    report = [
        "# Narrows 固定近似点仿射 LOOCV\n",
        "日期：2026-11-28。只计算点坐标变换与诊断；未生成配准栅格、移动点位、筛除点或选择最好的一折。\n",
        f"**四折留出地面误差为{min(errors):.1f}–{max(errors):.1f}米，LOOCV RMSE={summary['loocv_rmse_ground_m']:.1f}米。** 这四个近似对应在当前几何下表现不稳定，不能据此定位小型堡垒的精确边界。误差同时包含近似对应、图面概化、模型假设及外推几何的影响，不能单凭这次验证归因于某一个点。\n",
        "## 坐标、拟合与距离约定\n",
        "- 原始输入：`data/narrows_trial_points.csv`的4行，点ID及像素/目标坐标完全保留。`fixed_inputs.csv`另存本次实际使用值及坐标转换。\n",
        "- 源坐标(u,v)：零起算像素索引，(0,0)为左上像元中心，u向右、v向下。直接使用CSV整数，未翻转y、未加减0.5。若另用图像左上外边缘为原点，中心坐标应为(u+0.5,v+0.5)，本次未切换该约定。\n",
        "- 目标以CSV的EPSG:3857 X/Y为准；其另列经纬度经过舍入，只用于核对，不作第二份输入。所有拟合均先将3857转换至WGS84 / UTM 18N（EPSG:32618，米），`always_xy=True`。这不是给1845年原图指定现代基准。\n",
        "- 每轮3点分别解仿射；为数值稳定只对源坐标作中心化及单一等比例归一化，再还原参数。全部4点结果由等权最小二乘独立求得，不平均四折参数。\n",
        "- 主距离：WGS84测地反算，从留出点的现代参考位置指向预测位置。误差E/N是UTM格网分量；方位角为测地北顺时针。没有将3857坐标差当成地面米。UTM/PDF图中的格网米与CSV测地米已分开标注。\n",
        "## 每轮留出预测\n",
        "预测坐标为EPSG:32618；正北偏西等方向均指“参考→预测”。完整经纬度及3857预测值也保存在`loocv.csv`。\n",
        "| 留出点 | 预测E | 预测N | 测地方位角 | 方向 | 地面距离m | 几何标记 |\n|---|---:|---:|---:|---|---:|---|",
    ]
    for f in folds:
        az=f["bearing_observed_to_predicted_deg"]
        zhdir=(f"北偏西{360-az:.1f}°" if az>270 else f"南偏东{180-az:.1f}°")
        report.append(f"| {f['held_out']} | {f['predicted_e_32618']:.2f} | {f['predicted_n_32618']:.2f} | {az:.2f}° | {zhdir} | {f['error_ground_geodesic_m']:.1f} | {f['geometry_status']} |")
    report += [
        "\n## 非共线性与稳定性\n",
        "四折源、目标三点均非共线，均可数值求解；但非共线不等于几何良好。以下最小角/条件数分别为源/目标。条件数使用中心化、以单一RMS半径归一化的设计矩阵，避免原始像素或UTM坐标偏置主导数值。\n",
        "| 留出点 | 最小角：源/目标 | 条件数：源/目标 | 留出点外推放大系数 | 标记 |\n|---|---:|---:|---:|---|",
    ]
    for g,f in zip(geometries,folds):
        report.append(f"| {g['held_out']} | {g['source_min_angle_deg']:.2f}° / {g['target_min_angle_deg']:.2f}° | {g['source_normalized_design_condition']:.2f} / {g['target_normalized_design_condition']:.2f} | {f['barycentric_l2_amplification']:.2f} | {g['joint_status']} |")
    report += [
        "\n预设诊断阈值：任一侧最小角<5°、归一化条件数>30或三角形质量<0.05，记unstable；否则最小角<10°、条件数>15或质量<0.15记caution。它们是公开的筛查规则，不是通用精度认证；没有据阈值删折。面积、质量、边长比及各侧状态见`triangle_geometry.csv`。\n",
        "四个留出点均位于各自训练三角形外，属于外推；重心权重及其L2范数记录在表中。范数表示参考点扰动在该预测位置的几何放大特性，不是实测误差。C02-R留出折源最小角仅4.69°，且外推放大较强；不能因此断言C02-R是唯一错误点。\n",
        "## 固定Fort Lafayette符号点的敏感性\n",
        "沿用已有`notes/narrows_audit.md`中的原像素 **(3515,2485)**，五个模型完全相同。它是地图符号代表点，不是建筑实测点，不参与任何拟合，也没有现代真值用来计算堡垒位置精度。四个三点模型对它均作外推。\n",
        "| 模型 | 预测经度 | 预测纬度 | 与四点LS预测距离m |\n|---|---:|---:|---:|",
    ]
    for f in forts:
        report.append(f"| {f['model']} | {f['predicted_lon_4326']:.7f} | {f['predicted_lat_4326']:.7f} | {f['distance_to_all4_prediction_ground_m']:.1f} |")
    report += [
        f"\n四折预测两两最大地面间距 **{summary['fort_max_pairwise_ground_m']:.1f}米**，出现在留出C01-A与留出C03-R两折之间。四折位置近乎沿同一轴线展开；这是本四点集与模型的敏感性表现，不是概率分布、置信区间或堡垒实际范围。所有6个两两间距见`fort_pairwise_separation.csv`。\n",
        "## 全部四点最小二乘\n",
        "原像素索引公式：E=b0+b1·u+b2·v，N=c0+c1·u+c2·v；输出为EPSG:32618。\n",
        f"```text\nE = {full_raw[0,0]:.9f} + ({full_raw[1,0]:.12f})*u + ({full_raw[2,0]:.12f})*v\nN = {full_raw[0,1]:.9f} + ({full_raw[1,1]:.12f})*u + ({full_raw[2,1]:.12f})*v\n```\n",
        f"四点训练残差地面RMSE **{summary['all4_training_rmse_ground_m']:.1f}米**，属于拟合内残差，不是独立精度。参数完整精度见`affine_coefficients.csv`；各点残差见`all4_training_residuals.csv`。不能用这个较小的训练数值替代LOOCV误差。\n",
        "**这次K02已在三折训练和四点最终LS中参与拟合，原先的独立检查身份仅在“留出K02”的那一折成立。全部四点最终参与后，不再有额外独立检查点。** 不挑最低误差折、不按误差移动坐标；若以后用结果挑点或调模型，须另备新的独立检查依据。\n",
        "## 文件与数值复核\n",
        "脚本：`scripts/narrows_affine_loocv.py`；图：`data/diagnostics/affine_loocv/diagnostics.png`及同名PDF；表与完整元数据在同目录。运行示例：\n",
        "```powershell\n& 'C:/Users/Yiming/anaconda3/python.exe' scripts/narrows_affine_loocv.py\n```\n",
        "运行通过坐标转换往返、三点训练插值、直接3×3求解对照、四折PRESS恒等式及最小二乘残差正交复核；容差与环境版本见`run_metadata.json`。raw和输入CSV的SHA-256运行前后相同。没有训练模型、重采样原图、写入配准副文件、commit或push。\n",
        f"输入CSV SHA-256：`{start_hash['input_csv']}`\n\n原JP2 SHA-256：`{start_hash['raw_jp2']}`\n",
    ]
    (ROOT/"notes/narrows_affine_loocv.md").write_text("\n".join(report),encoding="utf-8")
    # Static diagnostic figure; position panels use equal metric axes.
    colors=plt.get_cmap("tab10")(np.arange(4))
    fig,axs=plt.subplots(2,2,figsize=(13,10),layout="constrained")
    ax=axs[0,0]
    for i,id_ in enumerate(ids):
        ax.scatter(*source[i],color=colors[i],s=60);ax.annotate(id_,source[i],xytext=(5,5),textcoords="offset points")
    ax.scatter(*FORT_PIXEL,marker="*",c="black",s=130,label="Fort Lafayette symbol")
    ax.invert_yaxis();ax.set_aspect("equal");ax.set(xlabel="Original pixel column u",ylabel="Original pixel row v (down)",title="Fixed source positions (no fitted overlay)");ax.legend(fontsize=8)
    ax=axs[0,1];origin=target.mean(axis=0)
    for i,((predfun,hold),f) in enumerate(zip(models,folds)):
        p=predfun(source[hold])[0];o=target[hold];x,y=(o-origin)/1000;dx,dy=(p-o)/1000
        ax.scatter(x,y,c=[colors[i]],s=40)
        ax.annotate("",(x+dx,y+dy),(x,y),arrowprops=dict(arrowstyle="->",color=colors[i],lw=1.8))
        ax.text(x,y,ids[hold],fontsize=8)
    ax.set_aspect("equal",adjustable="datalim");ax.set(xlabel="UTM E offset (km)",ylabel="UTM N offset (km)",title="Held-out residuals: reference -> prediction")
    ax=axs[1,0]
    for i,f in enumerate(folds):
        ax.bar(i,f["error_ground_geodesic_m"],color=colors[i])
        ax.text(i,f["error_ground_geodesic_m"],f'{f["error_ground_geodesic_m"]:.1f} m\n{f["geometry_status"]}',ha="center",va="bottom",fontsize=8)
    ax.set_xticks(range(4),ids,rotation=15);ax.set(ylabel="WGS84 geodesic error (m)",title="All 4 folds retained; approximate-point errors");ax.margins(y=.25)
    ax=axs[1,1]
    for i,p in enumerate(fort_positions):
        ax.scatter(*(p-full_fp),c=[colors[i]],s=60,label="omit "+ids[i]);ax.annotate(ids[i],p-full_fp,xytext=(5,5),textcoords="offset points",fontsize=8)
    ax.scatter(0,0,c="black",marker="*",s=130,label="All-4 least squares")
    ax.axhline(0,c="gray",lw=.5);ax.axvline(0,c="gray",lw=.5)
    ax.set_aspect("equal",adjustable="datalim");ax.set(xlabel="UTM E offset from all-4 prediction (grid m)",ylabel="UTM N offset (grid m)",title="Same Fort symbol: model sensitivity, not truth error");ax.legend(fontsize=8)
    fig.suptitle("Narrows affine LOOCV | fixed approximate points | WGS84 / UTM 18N fit",fontsize=14)
    fig.savefig(OUT/"diagnostics.png",dpi=180);fig.savefig(OUT/"diagnostics.pdf");plt.close(fig)
    print(json.dumps({k:summary[k] for k in ("loocv_rmse_ground_m","loocv_max_ground_m","fort_max_pairwise_ground_m","all4_training_rmse_ground_m")},indent=2))
    for f in folds:
        print(f["held_out"],f["geometry_status"],round(f["error_ground_geodesic_m"],3),f["error_direction"],"barycentric_l2",round(f["barycentric_l2_amplification"],3))


if __name__ == "__main__":
    main()

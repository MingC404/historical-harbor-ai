"""Annotate fixed CSV points directly on derivatives decoded from the raw JP2.

Reuses the existing trial-point catalog/roles and affine diagnostic hash helper.
Does not execute model fitting, edit the catalog, or write georeferencing metadata.
"""
from pathlib import Path
import csv
import json
from PIL import Image, ImageDraw, ImageFont
from narrows_affine_loocv import sha

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/loc_2004629241_ct001258.jp2"
CSV = ROOT / "data/narrows_trial_points.csv"
OUT = ROOT / "data/previews/historical_point_locator"
EXPECTED = {"C01-A": (3583,2476), "C02-R": (3960,2480),
            "C03-R": (2745,2782), "K02-A": (2444,3001)}
FONT_PATH = Path("C:/Windows/Fonts/msyh.ttc")
RED, BLUE = "#d40000", "#005eb8"
FRAMES = ["#b65100", "#6b299b", "#24732c", "#005eb8"]


def font(size):
    return ImageFont.truetype(str(FONT_PATH), size)


def cross(d, xy, color, length=20, width=2):
    x,y = xy
    # Small empty center preserves the map feature under the nominal pixel center.
    for line in [(x-length,y,x-2,y),(x+2,y,x+length,y),
                 (x,y-length,x,y-2),(x,y+2,x,y+length)]:
        d.line(line, fill="white", width=width+2)
        d.line(line, fill=color, width=width)


def label(d, xy, text, color, size=30):
    f=font(size)
    box=d.multiline_textbbox(xy,text,font=f,spacing=7)
    d.rectangle((box[0]-8,box[1]-6,box[2]+8,box[3]+7),fill="white",outline=color,width=1)
    d.multiline_text(xy,text,font=f,fill=color,spacing=7)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    hashes={"raw_jp2":sha(RAW),"input_csv":sha(CSV)}
    with CSV.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==4
    for r in rows:
        assert (int(r["source_pixel_x"]),int(r["source_pixel_y"]))==EXPECTED[r["id"]]
        assert r["target_crs"]=="EPSG:3857"
    with Image.open(RAW) as jp2:
        assert jp2.format=="JPEG2000" and jp2.size==(10583,7546)
        jp2.load()  # Decode actual original JP2, not prior JPEG thumbnails.
        raw=jp2.convert("RGB")
    records=[]
    for i,r in enumerate(rows):
        id_=r["id"];u,v=EXPECTED[id_];check=id_=="K02-A"
        role="检查点，不参与当前三点拟合" if check else "试用GCP"
        color=BLUE if check else RED
        box=(u-450,v-375,u+450,v+375)
        assert 0<=box[0]<box[2]<=raw.width and 0<=box[1]<box[3]<=raw.height
        crop=raw.crop(box)
        zoom=crop.resize((1800,1500),Image.Resampling.NEAREST)
        header,footer=140,195
        canvas=Image.new("RGB",(1800,header+zoom.height+footer),"white")
        canvas.paste(zoom,(0,header));d=ImageDraw.Draw(canvas)
        d.text((28,15),f"{id_}  |  {role}",font=font(36),fill=color)
        d.text((28,69),f"LOC 1845 原始JP2局部｜像素({u}, {v})｜仅显示放大2倍，不新增细节",font=font(27),fill="black")
        # Pixel-center mapping under crop+resize: (u-x0+0.5)*scale-0.5.
        sx=zoom.width/crop.width;sy=zoom.height/crop.height
        px=(u-box[0]+.5)*sx-.5;py=header+(v-box[1]+.5)*sy-.5
        cross(d,(px,py),color,length=24,width=2)
        label(d,(px+65,py-115),f"{id_}\n{role}",color,size=29)
        y=header+zoom.height+14
        d.text((28,y),f"目标 EPSG:3857：X = {r['target_x_3857']}    Y = {r['target_y_3857']}    单位：米",font=font(30),fill="black")
        d.text((28,y+48),f"原图裁切范围：x=[{box[0]}, {box[2]})，y=[{box[1]}, {box[3]})；原图左上像元中心=(0,0)，y向下。",font=font(25),fill="black")
        d.text((28,y+92),"十字严格使用CSV像素；是近似对应的建议位置，不是精确测量点。此图未配准。",font=font(25),fill="black")
        d.text((28,y+132),"目标X/Y来自CSV原值；不据误差移动点位。",font=font(25),fill="black")
        path=OUT/f"{id_}_historical_detail.png"
        canvas.save(path)
        records.append(dict(id=id_,role=role,source_pixel_x=u,source_pixel_y=v,
                            source_pixel_convention="zero-based pixel centers; top-left center (0,0); y down",
                            crop_edge_bounds=list(box),crop_width=900,crop_height=750,
                            scale_x=sx,scale_y=sy,header_height=header,
                            output_cross_center_x=px,output_cross_center_y=py,
                            target_x_3857=r["target_x_3857"],target_y_3857=r["target_y_3857"],
                            target_crs="EPSG:3857",frame_color=FRAMES[i],detail_path=str(path.relative_to(ROOT))))
    # Whole-chart image with all local crop extents, each traced from source edges.
    width=3600;height=round(raw.height*width/raw.width)
    chart=raw.resize((width,height),Image.Resampling.LANCZOS)
    header,footer=150,210
    canvas=Image.new("RGB",(width,header+height+footer),"white")
    canvas.paste(chart,(0,header));d=ImageDraw.Draw(canvas)
    d.text((35,15),"LOC 1845 历史海图：四点定位与局部图范围",font=font(44),fill="black")
    d.text((35,83),"红色：C01-A / C02-R / C03-R 试用GCP     蓝色：K02-A 检查点，不参与当前三点拟合",font=font(32),fill="black")
    sx=width/raw.width;sy=height/raw.height
    callouts={"C01-A":(1040,700),"C02-R":(1470,920),"C03-R":(420,850),"K02-A":(400,1335)}
    for frame_index,r in enumerate(records,1):
        u,v=r["source_pixel_x"],r["source_pixel_y"]
        px=(u+.5)*sx-.5;py=header+(v+.5)*sy-.5
        x0,y0,x1,y1=r["crop_edge_bounds"]
        # Source crop edges are index coordinates -0.5 away from the pixel centers.
        rect=(x0*sx-.5,header+y0*sy-.5,x1*sx-.5,header+y1*sy-.5)
        d.rectangle(rect,outline=r["frame_color"],width=3)
        label(d,(rect[0]+8,rect[1]+8),str(frame_index),r["frame_color"],size=27)
        color=BLUE if r["id"]=="K02-A" else RED
        cross(d,(px,py),color,length=13,width=2)
        lx,ly=callouts[r["id"]]
        d.line((px,py,lx+10,ly+25),fill=color,width=2)
        label(d,(lx,ly),f"{r['id']}  {r['role']}\n局部范围：框{frame_index}",color,size=28)
        r["overview_cross_center_x"]=px;r["overview_cross_center_y"]=py
        r["overview_frame_output_bounds"]=list(rect)
    y=header+height+18
    d.text((35,y),"全图按比例缩小；外框与局部图裁切范围严格一致。局部图直接从原始JP2解码并裁切。",font=font(30),fill="black")
    for i,r in enumerate(records):
        x0,y0,x1,y1=r["crop_edge_bounds"]
        d.text((35+(i%2)*1780,y+50+(i//2)*50),f"框{i+1} {r['id']}：x=[{x0},{x1})  y=[{y0},{y1})",font=font(28),fill=r["frame_color"])
    overview=OUT/"all_four_historical_overview.png"
    canvas.save(overview)
    canvas.save(OUT/"all_four_historical_overview.jpg",quality=93,subsampling=0)
    for r in records:
        # Inverse mapping must recover the original CSV pixel centers exactly.
        u=r["crop_edge_bounds"][0]+(r["output_cross_center_x"]+.5)/r["scale_x"]-.5
        v=r["crop_edge_bounds"][1]+(r["output_cross_center_y"]-140+.5)/r["scale_y"]-.5
        assert abs(u-r["source_pixel_x"])<1e-10 and abs(v-r["source_pixel_y"])<1e-10
    assert sha(RAW)==hashes["raw_jp2"] and sha(CSV)==hashes["input_csv"]
    metadata=dict(raw_path=str(RAW),raw_format="JPEG2000",raw_decoded_size=list(raw.size),
                  method="Pillow JPEG2000 full decode; local crop only; nearest-neighbor detail display; Lanczos overview",
                  pixel_center_mapping="out=(source_index-crop_edge_start+0.5)*scale-0.5 + margin",
                  overview_width=width,overview_height=height,overview_header=150,
                  overview_scale_x=sx,overview_scale_y=sy,sha256=hashes,files_unchanged=True,
                  points=records,date="2026-11-28")
    (OUT/"locator_manifest.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
    with (OUT/"copy_target_coordinates.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(["id","role","source_pixel_x","source_pixel_y","target_x_3857","target_y_3857","target_crs"])
        for r in records:
            w.writerow([r[k] for k in ("id","role","source_pixel_x","source_pixel_y","target_x_3857","target_y_3857","target_crs")])
    print(overview)
    for r in records: print(ROOT/r["detail_path"])
    print("PASS: original JP2 decoded; CSV coordinates unchanged; crop/resize inverse checks passed; input hashes unchanged")


if __name__=="__main__":
    main()

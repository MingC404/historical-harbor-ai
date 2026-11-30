# Narrows 配准准备：人工审阅稿

日期：2026-11-28。Fort Lafayette 为变化研究对象；不作控制点。未训练模型、开发网页或执行配准；没有拟合变换、误差结果或已确认控制点。

## 先看结论

找到 **4处控制点候选地点线索、2处拟留检查的地点线索**，另有2处因重建排除。它们尚未形成经过双侧精确锚点核验的点对，**当前可直接采用的点对为0**。不是6对已就绪点，更未达到6–10对控制点加3–5对独立检查点的要求。此结论反映已检查资料中的证据不足，不等于当地绝不存在可用点。

`data/narrows_candidates.csv` 是主审阅表。`data/reference/review_imagery_manifest.json` 记录每幅历史窗口、现代瓦片URL与坐标范围。配对图仅供查找：左侧原像素650×650，右侧现代768×768，**两侧比例尺不同，不能据并排位置直接点击对应点**。没有给未识别的历史建筑强行指定符号；精确锚点坐标留空。C/K 为拟议用途，全部候选待审；R 为排除项。

## 主图的配准信息

主图：[LOC 2004629241](https://www.loc.gov/item/2004629241/)，资源 `ct001258`，1845年出版，10583×7546。以下为同一扫描资源的官方原像素局部目读，未在本地重新解码JP2。

| 项目 | 已读信息及处理 |
| --- | --- |
| 比例尺 | `Statute Miles`，0–5英里；`Scale of Yards`，0–10,000码。没有从已检查注记确认数值比例尺分母。局部量读约：5英里≈1147原像素，10000码≈1305原像素，两者均约7米/原像素；仅是扫描上的粗量度，非固定地面分辨率或精度保证，也不能据馆藏纸张尺寸反算正式比例尺。 |
| 经度 | 上边框明确 `Longitude West of Greenwich`；下边框明确以纽约市政厅子午线起算。上框可见74°15′、74°10′、74°05′、74°00′、73°55′等。上下框不能不加区分地读取。 |
| 市政厅经度 | 左侧专有经度/磁差注记给出市政厅相对Greenwich的经度（约74°00′W），并列时间形式；秒数字形尚需人工二读，本次不录入可用于换算的精确值。 |
| 纬度 | 图框可见40°40′、40°35′等纬线刻度；需按原图逐线读，不以纸边或折痕当格网。 |
| 磁差 | Sandy Hook，January 1844，约5°51′ West。航向说明使用罗盘方位；磁差不是整幅图应旋转的角度，不据此旋转图框。 |
| 测绘与年代 | 标题说明基于三角测量。左侧Notes列举1835、1836–1837、1840、1842及1844年的测深/更新；1845是出版年，不代表全部内容同年测绘。Narrows陆上建筑的具体测量时间仍未知。 |
| 水深/岸线 | 水深为英尺，折算到1835年10月23–24日观测的最低大潮低水；点纹表达6、12、18、22英尺等水深区。另提Sandy Hook 1844岸线与1836岸线区分。因此点纹不等于陆地、图示潮汐基准不等于现代垂直基准，也没有因此确认Narrows岸线定义。 |
| 投影/水平基准/椭球 | **未知**。没有找到明确的投影或现代EPSG标识；不得因为存在经纬网就设成WGS84、NAD83或Mercator。 |
| 扫描影响 | 原图有折痕、纸色差和局部线条变形。候选点应避开折痕；格网可帮助诊断，不代替历史—现代地物连续性证据。 |

证据图：[标题与潮汐说明](../data/previews/georef_review/loc_title_notes.jpg)、[图示比例尺](../data/previews/georef_review/loc_scale.jpg)、[经度/磁差/测绘年代说明](../data/previews/georef_review/loc_longitude_survey_notes.jpg)、[上图框](../data/previews/georef_review/loc_top_graticule.jpg)。各区域原像素范围和URL见 `data/reference/review_assets.csv`。

## 地点审阅顺序

| ID / 拟议用途 | 历史连续性证据 | 拟核查的精确锚点与当前障碍 | 配对图 |
| --- | --- | --- | --- |
| C01 Fort Hamilton / 控制候选 | LPC LP-0953确认1825–1831的casemate fort；但海向墙后来拆除，1937–1938改建，桥梁建设又移除北端部分。Army确认caponier仍存。 | 优先调查陆侧V形caponier的原墙基尖端或与旧外墙交接角；不使用海向墙、北端截断端点、现代屋顶或“堡垒中心”。历史图仅有小型堡垒符号，尚不能分辨caponier的同一拐角；需要1845年前工程平面与现状测绘。地点对应较强，角点对应低可信。 | [C01](../data/previews/georef_review/C01_pair.png) |
| C02 New Utrecht Reformed Church / 控制候选 | LPC LP-0172E确认教堂1828年建；相邻parish house为1892年，不能混用。 | 拟用1828石质教堂临18th Avenue正立面北端原墙基角，须以平面图确定，不用后建parish house、树冠、围栏、Liberty Pole或其影子。海图New Utrecht建筑群未标出可唯一确定的教堂身份；历史符号位置未定。地点连续性中等，点位低可信。 | [C02](../data/previews/georef_review/C02_pair.png) |
| C03 Billiou–Stillwell–Perine House / 控制候选（扩大范围） | LPC LP-0380列出约1679、1700、1750、1790、1830各阶段；建筑主体早于主图。 | 拟用靠Richmond Road的前部石砌翼原墙基临街端角，须先区分各翼。历史图未标名，多个房屋符号尚不能唯一识别；现代树木遮挡，不能用屋檐代地面角。低可信，需19世纪地籍及现状平面。 | [C03](../data/previews/georef_review/C03_pair.png) |
| C04 Alice Austen House / 控制候选 | LPC LP-0371记载1844为L形，1846向北增建为T形；博物馆另说明长期改造和1984–1985修复。 | 仅调查1844以前西侧石砌厨房翼原墙基的西端角；不取1846北翼、外廊或现代整体屋顶中心。海图沿岸小房屋未能唯一对应此宅，旧翼地面角在正射图中不清。低可信。 | [C04](../data/previews/georef_review/C04_pair.png) |
| K01 Old New Dorp Moravian Church / 检查点保留线索（扩大范围） | 官方LPC GIS含旧教堂地点，但LP-01030状态为NOT DESIGNATED；不能把该GIS记录当作已获指定或建筑年代证明。 | 待核查旧教堂（不是邻近新教堂）的原始前立面墙基端角。须先确认1763旧建筑原址连续性、与1844/1845新教堂区别、以及海图实际绘制年代；当前仅为低可信地点线索，不算已获得检查点。 | [K01](../data/previews/georef_review/K01_pair.png) |
| K02 Richmond Road × New Dorp Lane / 检查候选（扩大范围） | LPC收录的考古报告说明两条道路历史悠久；官方LION能确定现代公共节点。但道路历史名称不能证明交点未平移。 | 拟用两条道路中心线的几何交点。历史搜索窗中New Dorp西侧T形交汇约在原图(2410,3030)，仅目读搜索位置；现代LION共同端点为(-74.119787152,40.575823781)，EPSG:4326。需核对19世纪地籍、道路拓宽/转角和路权界，不能用交通岛或现代斑马线中心替代。低可信，尚未建立精确点对。 | [K02](../data/previews/georef_review/K02_pair.png) |

详细字段、原图窗口及现代定位用坐标见CSV。所有“拟用角点”都是下一步核查目标，而不是已证实1845年与2024年共同存在的同一角点。

### 明确排除

- R01 Fort Tompkins：NPS记载1859–1876重建，现墙角不是1845年旧堡墙角；[反例配对](../data/previews/georef_review/R01_pair.png)。
- R02 原Fort Richmond / 今Battery Weed：NPS记载1847–1862重建；不取现半六角轮廓、外墙或中心；[反例配对](../data/previews/georef_review/R02_pair.png)。
- Fort Lafayette、变化岸线、码头、现代桥塔全部排除。桥塔与旧堡所在地点的关系是研究问题，不是稳定控制证据。
- 同一堡垒的数个角不拆成多个独立地理分布点；New Utrecht两座不同年代建筑也不混作一座。

重建资料：[NPS Fort Wadsworth history](https://www.nps.gov/gate/learn/historyculture/ftwad.htm)。Fort Hamilton改建证据：[LPC LP-0953第2页](https://s-media.nyc.gov/agencies/lpc/lp/0953.pdf)；caponier证据：[Army Harbor Defense Museum](https://history.army.mil/Army-Museum-Enterprise/Find-an-Army-Museum/Harbor-Defense-Museum/)。其余本地报告：`data/reference/lpc_0172E.pdf`、`lpc_0380.pdf`、`lpc_0371.pdf`；原URL及日期见来源表。

## 现代参考与坐标约定

- 采用[NYC OTI官方2024正射影像服务](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer)：ArcGIS Item `423f15185bd04f8dad8d99fba736772f`，owner=`maps.nyc.data`，机构署名NYC OTI。Item明确称2024采集；具体飞行日、传感器和原生地面分辨率未知，不能以2026服务更新日期充当拍摄日期。
- 该服务栅格坐标为Web Mercator，WKID102100/latestWKID3857，米；选用LOD18，格网像元约0.597164米（不是本地真实地面距离，也不是位置精度）。服务Item的4326范围描述不改变瓦片3857坐标系。
- 每处用3×3官方瓦片无缩放拼成768×768现代局部；JGW采用像元中心坐标，manifest范围采用外边缘。附PRJ文本描述EPSG:3857；若ArcGIS未自动识别JPEG坐标系，应只为这些现代JPEG指定3857，或直接使用官方服务。绝不能给历史JP2照抄3857。
- LPC地点GIS原服务为EPSG:2263，查询输出4326；其点通常是建筑/地块位置标记，**不是墙角实测坐标**。CSV的locator_lon/lat只帮助查找。官方LION也为2263，本次查询输出4326；K02为两条具名道路的共享端点，并非人工历史稳定性确认。
- 数据访问日期2026-11-28；现代服务、Item、LPC及LION元数据已保存。完整请求与文件清单见 `data/reference/review_assets.csv`。未使用普通在线地图作为精确现代锚点。

## 数量不足与范围选择

原Narrows窗口内主要是堡垒、沿岸建筑和大幅变化的海岸。排除重建堡垒后，剩余地点证据不足；C03、K01、K02已扩大到Dongan Hills/New Dorp方向，仍未解决历史符号与精确地面角对应。分布也偏Staten Island西南侧，不能称为包围Fort Lafayette的合理控制网。

建议先选其中一种路径：

1. **扩大参照范围、保持研究对象不变**：继续查找Bay Ridge/New Utrecht、Staten Island内陆的1845年前建筑与地籍路口；必要时向Brooklyn更内陆扩展。先建立19世纪地籍/工程平面与海图之间的身份链，再选分布包围分析区的6–10对控制候选，另留3–5对空间独立检查候选。格网只作辅助定位诊断，不冒充这些地物点。
2. **缩小分析范围**：若只研究Fort Lafayette周边的小窗口，先补Fort Hamilton早期工程图与现代实测资料；明确只能作局部位置关系探索。缩小分析区不会凭空增加控制点，也不能在点数与几何条件不足时宣称已可做可靠配准。

## 下一步 ArcGIS Pro 操作（待人工通过后执行）

1. 新建Map，以官方现代正射服务为参考，确认其3857坐标。为后续本地距离评估选择适用的投影，例如NAD83 / New York Long Island（EPSG:2263，US survey foot）；记录所选地理变换，误差如以米报告须明确换算。历史图投影未知不妨碍以现代参考建立经验配准，但不得为原图直接Define Projection。
2. 复制JP2到工作目录，校验与raw一致；将工作副本加入项目。先用本审阅材料和地标报告逐点确认旧建筑身份、原墙基/道路交点；必要时加工程图、官方建筑轮廓和更早正射影像。点表填入人工结论、精确历史像素、现代目标坐标/CRS和依据。当前CSV不可直接作为链接表导入。
3. **在点击前固定控制/检查分组**。审核通过的检查点始终不参与拟合；不足3–5个独立检查点时明确报告不足。避免将同一建筑多角或同一路口邻近点分到两组。
4. 选择工作栅格，Imagery → Georeference，先Fit To Display/手动粗移以便导航。Add Control Points时先点历史影像，再点现代参考；不要开启自动匹配。原像素坐标以左上向下计数，ArcGIS源栅格坐标可能用不同轴向，不能把CSV像素数盲填到From X/Y。
5. 人工通过并且分布合格后，先试1st Order Polynomial（Affine，至少3个不共线点；实际应有冗余），必要时比较Similarity。不要为降低训练残差直接升级高阶或Spline。当前尚无足够可靠点，不在本次尝试变换。
6. 在Control Point Table检查误配和残差，结合点位证据复核，不能只按残差删除不利点。将预留检查点保持Use Control Point关闭或完全另表；以后用固定变换独立量测其偏差，单独汇报检查RMSE、最大偏差、方向和单位。低拟合RMS不代表历史真实性或独立验证通过。
7. 准备阶段只导出人工审阅后的链接表及记录；**本次不点Save、Save As New或Warp，不向历史原图写入配准副文件**。今后经审阅执行时先保留链接表，再另存结果；Save与Save As New的行为不同，后者会重采样，不能覆盖raw。

软件步骤依据：[Esri Georeferencing tools](https://pro.arcgis.com/en/pro-app/3.6/help/data/imagery/georeferencing-tools.htm)、[Esri历史影像配准教程](https://learn.arcgis.com/en/projects/georeference-imagery-in-arcgis-pro/)。

6. 用预留检查点独立测量变换后的预测位置与现代目标位置差异，记录各点误差向量、单位与检查RMSE；检查点不加入拟合。训练/拟合点的低RMS不能证明绝对精度。观察残差是否随方向或位置系统变化，不以高阶变形追求零残差。
7. 点数、几何分布或连续性证据不足时停止在准备阶段；不要为凑点降低标准。后续若开展试配准，导出链接表与报告到工作目录，检查通过后才另存配准成果；raw始终保留。本次未执行上述拟合、保存变换或重采样操作。

ArcGIS步骤依据：[Esri Georeferencing tools](https://pro.arcgis.com/en/pro-app/3.6/help/data/imagery/georeferencing-tools.htm)、[Esri historical imagery tutorial](https://learn.arcgis.com/en/projects/georeference-imagery-in-arcgis-pro/)。

### 补充来源与下载限制

- LPC GIS图层的dataLastEditDate为2023-12-15，服务lastEditDate较晚；本地快照不代表现场建筑实测。LION图层dataLastEditDate为2026-11-23。两者均在2026-11-28访问。
- 旧Moravian教堂LP-1030/1031的尝试下载未取得可用报告，未反复重试，未据此确认连续性。NYC GeoSearch对Richmond Road与New Dorp Lane的文本请求未返回地点；已改用官方LION几何共享端点核对，保留空结果JSON说明过程。
- 现代正射JPEG附JGW和PRJ，仅现代文件有空间参考旁车。配对PNG是排版图，无统一坐标系；历史JPEG也没有被赋予现代坐标。

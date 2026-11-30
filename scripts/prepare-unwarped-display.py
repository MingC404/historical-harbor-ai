"""Create an unwarped crop and presentation-only uniform scale/translation metadata."""
from pathlib import Path
from PIL import Image
import json
root=Path(__file__).resolve().parents[1];assets=root/'docs/assets'
Image.MAX_IMAGE_PIXELS=None
crop=[1800,500,6000,4600]
with Image.open(root/'data/raw/loc_2004629241_ct001258.jp2') as im:im.crop(crop).convert('RGB').save(assets/'historical-unwarped-context.jpg',quality=93)
frame=json.loads((assets/'harbor-common-frame.json').read_text())
e=frame['extent'];w,h=frame['dimensions'];s=.42
# One existing correspondence anchors presentation translation. No parameters are fitted.
px=(-8241269.9-e['xmin'])/(e['xmax']-e['xmin'])*w
py=(e['ymax']-4954796.0)/(e['ymax']-e['ymin'])*h
record={'source':'data/raw/loc_2004629241_ct001258.jp2','raw_crop_ltrb':crop,'asset':'historical-unwarped-context.jpg','dimensions':[4200,4100],'display_uniform_scale':s,'display_x':px-s*(3583-crop[0]),'display_y':py-s*(2476-crop[1]),'canvas_dimensions':[w,h],'modern_reference':'harbor-common-modern.jpg','basis':'Presentation-only uniform scale plus translation at the existing P1 correspondence. No rotation, shear, affine coefficients, local deformation or refitting. Not a translation-only computational registration.','limitations':'Visual placement only. The original chart geometry is unchanged; scale is a display choice. The map extents are not claimed to be registered.'}
(assets/'historical-unwarped-display.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record))

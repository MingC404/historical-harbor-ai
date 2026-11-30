"""Convert saved Labelme polygons; later polygons win and uncovered pixels stay 255."""
import argparse
from waterland_data import export_masks_and_tiles,audit_package
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--package',default='data/annotations/narrows_v1');p.add_argument('--review',nargs='*',default=[],help='Explicitly mark these manually reviewed region JSONs after human inspection');a=p.parse_args()
    export_masks_and_tiles(a.package,a.review);print(audit_package(a.package))

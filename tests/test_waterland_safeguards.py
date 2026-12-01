"""Meaningful safeguards; synthetic unit fixtures never enter project annotations/results."""
import sys,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from waterland_data import rasterize_annotation,confusion_matrix,iou_from_confusion,read_json,validate_regions,audit_package
from waterland_training import train_run
ROOT=Path(__file__).resolve().parents[1]
class AnnotationSafeguards(unittest.TestCase):
    def test_rectangle_then_water_then_ignore_preserves_order(self):
        ann={'imageWidth':8,'imageHeight':8,'shapes':[{'label':'land','shape_type':'rectangle','points':[[7,7],[1,1]]},{'label':'water','points':[[2,2],[6,2],[6,6],[2,6]]},{'label':'ignore','points':[[3,3],[4,3],[4,4],[3,4]]}]}
        a=np.array(rasterize_annotation(ann,(8,8)))
        self.assertEqual(a[0,0],255);self.assertEqual(a[1,1],1);self.assertEqual(a[2,2],0);self.assertEqual(a[3,3],255)
    def test_uncovered_pixels_are_ignore(self):
        ann={'imageWidth':8,'imageHeight':8,'shapes':[{'label':'land','shape_type':'polygon','points':[[1,1],[3,1],[3,3],[1,3]]}]}
        a=np.array(rasterize_annotation(ann,(8,8)));self.assertEqual(a[0,0],255);self.assertEqual(a[2,2],1);self.assertEqual(int((a==0).sum()),0)
    def test_later_ignore_polygon_is_preserved(self):
        ann={'imageWidth':8,'imageHeight':8,'shapes':[{'label':'water','points':[[0,0],[7,0],[7,7],[0,7]]},{'label':'ignore','points':[[2,2],[5,2],[5,5],[2,5]]}]}
        a=np.array(rasterize_annotation(ann,(8,8)));self.assertEqual(a[0,0],0);self.assertEqual(a[3,3],255)
    def test_ignore_does_not_affect_iou(self):
        cm=confusion_matrix(np.array([0,1,255,1]),np.array([0,0,1,1]));m=iou_from_confusion(cm);self.assertEqual(m['valid_pixels'],3);self.assertEqual(m['water'],.5);self.assertEqual(m['land'],.5)
    def test_no_labels_never_means_perfect_score(self):
        m=iou_from_confusion(np.zeros((2,2),dtype=int));self.assertIsNone(m['mean']);self.assertIsNone(m['water'])
    def test_cross_split_overlap_is_rejected(self):
        spec=read_json(ROOT/'data/annotations/narrows_v1/regions.json');spec['regions'][2]['bounds']=spec['regions'][0]['bounds'];self.assertRaises(ValueError,validate_regions,spec)
    def test_fixed_buffer_is_real(self):
        gaps=validate_regions(read_json(ROOT/'data/annotations/narrows_v1/regions.json'));self.assertGreaterEqual(min(x['edge_gap_pixels'] for x in gaps),256)
    def test_current_package_integrity(self):
        package=ROOT/'data/annotations/narrows_v1';report=audit_package(package);self.assertFalse(any('mismatch' in issue or 'stale' in issue for issue in report['issues']))
    def test_training_guard_runs_before_outputs_or_torch(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'must_not_exist'
            with patch('waterland_training.audit_package',return_value={'ready':False,'issues':['unit fixture: no labels']}):
                with self.assertRaisesRegex(RuntimeError,'ANNOTATIONS NOT READY'):train_run(ROOT/'data/annotations/narrows_v1',target)
            self.assertFalse(target.exists())
if __name__=='__main__':unittest.main()

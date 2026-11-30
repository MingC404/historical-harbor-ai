"""Create a small Colab handoff ZIP from the current package; never includes raw/weights/secrets."""
import argparse,zipfile
from pathlib import Path
from waterland_data import audit_package
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--package',default='data/annotations/narrows_v1');p.add_argument('--output',default='.cache/narrows_colab_checkpoint.zip');a=p.parse_args();root=Path(__file__).resolve().parents[1];package=(root/a.package).resolve();out=(root/a.output).resolve();out.parent.mkdir(parents=True,exist_ok=True)
    files=[f for f in package.rglob('*') if f.is_file() and 'tiles' not in f.relative_to(package).parts]
    files += [root/'scripts'/name for name in ['waterland_data.py','waterland_training.py','convert_labelme_masks.py','import_waterland_results.py']]
    files += [root/'notebooks/waterland_pilot_colab.ipynb',root/'notes/annotation_guide_zh.md',root/'requirements-colab.txt']
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files:
            if not f.exists():raise FileNotFoundError(f)
            z.write(f,'harbor_checkpoint/'+f.relative_to(root).as_posix())
    print(f'Bundle: {out} ({out.stat().st_size/1024/1024:.1f} MiB). Raw scans, tiles, weights and environment excluded.')
    print('Annotation ready:',audit_package(package)['ready'],'; Colab rebuilds derived tiles from the saved JSON.')

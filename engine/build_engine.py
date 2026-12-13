"""Build a fresh Blender project from the included code and baked resources.
Run from a new background process. No current scene or saved preference is modified.
"""
from pathlib import Path
import os,sys,tempfile,shutil,time,hashlib
import bpy
if not bpy.app.background:
    raise RuntimeError('请用独立的 Blender 后台进程运行此脚本，以便保留当前窗口的内容。详见随包说明。')
if tuple(bpy.app.version[:2])<(5,3):
    raise RuntimeError('本工程是在 Blender 5.3 中制作的。请使用 Blender 5.3。')
if os.name!='nt':
    raise RuntimeError('本版的中英文字样依赖 Windows 等线和 Arial，请使用 Windows 版 Blender。')
base=Path(__file__).resolve().parent
for name in ('Dengb.ttf','arialbd.ttf'):
    if not (Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/name).exists():raise FileNotFoundError(name)
title='苏拉威西三号_行星发动机.blend'
sound='苏拉威西三号_点火.wav'
out=base/'重建结果'
out.mkdir(exist_ok=True)
dest=out/time.strftime('%Y%m%d_%H%M%S')
dest.mkdir(exist_ok=False)
for im in ['ion_sky.hdr','exposed.png','plating.png','gallery_A.jpg','gallery_B.jpg','gallery_R.jpg','gallery_S.jpg',sound]:
    if not (base/'assets'/im).is_file():raise FileNotFoundError(im)
with tempfile.TemporaryDirectory(prefix='sulawesi_',dir=out) as tmp:
    root=Path(tmp)
    package=root/'work'
    shutil.copytree(base/'src',package)
    for res in (base/'assets').iterdir():
        if res.is_file():shutil.copy2(res,package/res.name)
    shutil.copy2(base/'assets'/sound,dest/sound)
    sys.path.insert(0,str(package))
    sys.argv=[sys.argv[0],'--','QC']
    import model
    model.build()
    from kit import MAT
    MAT.clear()
    import project
    project.make(dest/title)
    bpy.ops.wm.open_mainfile(filepath=str(dest/title),use_scripts=False)
    assert len(bpy.data.scenes)==3
    print('SCENES',[(s.name,len(s.objects)) for s in bpy.data.scenes])
    for im in bpy.data.images:
        if im.source=='FILE':assert im.packed_file and im.size[0]>0
    assert len(bpy.data.sounds)==1 and bpy.data.sounds[0].packed_file
    assert all(Path(p).is_file() for p in bpy.utils.blend_paths(absolute=True,packed=False))
    bpy.ops.file.report_missing_files()
    print('REBUILT',dest/title,flush=True)
    print('SHA256',hashlib.sha256((dest/title).read_bytes()).hexdigest(),flush=True)

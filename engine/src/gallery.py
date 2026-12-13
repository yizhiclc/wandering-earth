"""Curated local render views in an ordinary image editor. No Python on open."""
import bpy,os,sys
from pathlib import Path
work=Path(__file__).resolve().parent
out=work.parent/'outputs'
def attach():
    imgs=[]
    for filename,label in [(work/'gallery_A.jpg','01    晨昏线  /  全景'),(work/'gallery_B.jpg','02    行星喷灯  /  仰视'),(work/'gallery_S.jpg','03    七点支撑  /  轴测'),(work/'gallery_R.jpg','04    分流脊  /  热端')]:
        if filename.exists():
            im=bpy.data.images.load(str(filename))
            im.name='▸  '+label
            im.pack()
            im.use_fake_user=True
            imgs.append(im)
    if not imgs:return
    for a in bpy.data.screens['Rendering'].areas:
        if a.type=='IMAGE_EDITOR':
            q=a.spaces.active
            q.ui_mode='VIEW'
            q.image=imgs[0]
            q.use_image_pin=True
            q.show_region_ui=False
            q.show_region_toolbar=False
            try:q.zoom_percentage=88.
            except:pass
        elif a.type=='PROPERTIES':
            try:a.spaces.active.context='OUTPUT'
            except:pass
    # Preserve the usual workspaces and put model and image views beside one another.
    for name in ['Layout','Rendering','Modeling','Scripting']:
        try:
            with bpy.context.temp_override(workspace=bpy.data.workspaces[name]):
                if bpy.ops.workspace.reorder_to_front.poll(): bpy.ops.workspace.reorder_to_front()
        except Exception as e:
            print('tab order',repr(e))
    for old,new in [('Layout','机组总览'),('Modeling','喷口细节'),('Rendering','成片预览'),('Scripting','工程说明'),('Animation','动画'),('Shading','材质'),('Compositing','合成')]:
        ws=bpy.data.workspaces.get(old)
        if ws:ws.name=new
    print('OPENING',bpy.context.window.workspace.name,bpy.context.screen.name,flush=True)
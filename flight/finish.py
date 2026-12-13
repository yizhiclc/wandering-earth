from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from setupshot import *

from finalpreset import configure
import shutil
proj=P/'云端之上_剪辑工程'
temp=P/'finished.blend'
decode=P/'sound-check.flac'
def textpage(name,body):
    tx=bpy.data.texts.new(name)
    tx.write(body)
    tx.use_fake_user=True
    tx.cursor_set(0,character=0)
    return tx
def guide():
    tx=textpage('01   说明  /  摄影机、喷流与时间线',"""云端之上
苏拉威西三号   /   从七号桥飞往近地空间
──────────────────────────────────────────────

24 帧/秒    1920 × 1080    1–1104 帧    46 秒
一台连续摄影机。世界坐标单位为米，原点设在发动机轴心的地面投影点。
按小键盘 0 查看相机，F12 渲染当前帧，Ctrl + F12 输出序列。
实体视图用于看结构，天光、离子束、云层、风雪与辉光可在 Cycles 中查看。
相机的近远裁剪、滚转、焦距和对焦距离都随高度变化。

01    时间线
     1    高架桥上的 21 号重载车
   109    离桥后撤，镜头从车头转向桥面
   231    回望七号桥，沿北侧支腿爬升
   277    风暴最密集的一段从这里开始
   511    掠过转向机构，雪粒开始减弱
   537    云层接管画面，贴镜雪粒退出
   595    云后首次看清整个喷口
   643    蓝白束流与高温井壁
   707    贴束上升，切线和地平线开始出现
   736    主喷口开始偏转
   901    机阵全景
  1104    地球半球

02    改变喷射方向
在大纲视图搜索「航向联控」。控制器在 14 号集合里。
本地 +Z 箭头指向喷焰吹出的正后方，−Z 是航行方向。
在物体属性的轴角旋转里修改角度，并更新对应关键帧。
主机保持中位至 30.625 秒，随后转向。最后偏转约 35°。
该角度为了表现联动而设定，不代表现实航天数据。
几何节点让每根光柱以当地喷口为转动中心，同一时刻的喷流轴线在三维空间平行。
透视会使远近光柱在画面中出现少许夹角。朝向地平线以下的站点会逐渐熄灭。
主喷管、灯光、离子束与热端共同运动。集合 01 内有随动推杆和柔性连接环。
若大幅改动早期关键帧，请同时检查相机与喷口、束流间的净空。

03    结构和灯光
01–06    机体、转向机构、承重支腿、点火主轴、环坝和冰原
07–10    喷流、大气、灯光和摄影机
11 / 16   七号桥近景、检修小车、轨道与沿线灯塔
12 / 15   高空体积云、近地雪、冰晶与卷雪
13 / 14   地形、全球云系、星空与发动机阵列
本片模型与原工程使用相同基准尺寸。中位高度 8 614 米，环坝外径 32 570 米。
原型参考《流浪地球》，结构、表面细节和运动机构均为重新设计与建模。
画面是原创镜头，节奏参考了用户提供的视频。没有使用影片画面或原片音频。

04    渲染和声音
本文件使用 Cycles 和 16 位 PNG 序列。默认输出在同级「云端之上_序列」。
场景使用几何节点、着色器和普通关键帧。驱动器只含 Blender 简单表达式。
体积云段计算量最大。检查构图时可把输出比例降至 25%，减少采样。
工程默认保留 24 次采样与 81 步体积上限，成片按场景复杂度分段设置。
机阵段将最少透明反弹设为 12，避免云层掠射角下地平线出现颗粒。
内嵌 48 kHz 双声道环境声，便于按机械和风雪节奏检查动作。
独立影片提供配乐与音效、纯音效两条可选音轨。
113 秒剪辑工程另含八条立体声分轨和独立图层。""")
    textpage('02   数据来源  /  地球与星空',"""地球和星空数据   /   MAPS & CREDITS

地形、昼夜分布和云图用于程序化材质。低空地貌、气候、云层厚度、
晨昏线、机阵分布与发光全部为镜头设计，画面不代表特定日期的观测。

A1     NASA Earth Observatory  /  Blue Marble Next Generation
        December 2004 • MODIS • Reto Stöckli, NASA GSFC
https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-topography/

A2     NASA Earth Observatory  /  Global topography and bathymetry
        Jesse Allen • GEBCO, British Oceanographic Data Centre
https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/topography-bathymetry-maps/

A3     NASA Earth Observatory  /  Blue Marble 2002 cloud composite
        Reto Stöckli • enhancements by Robert Simmon
https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/

A4     NASA Earth Observatory  /  Black Marble 2016
        Joshua Stevens • Suomi NPP VIIRS
https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/

A5     NASA Goddard Space Flight Center  /  Scientific Visualization Studio
        Deep Star Maps 2020 • Ernie Wright
https://svs.gsfc.nasa.gov/4851/

配乐    阿鲲《开启新征程》，由用户提供。仅在影片和剪辑工程中使用。
        本场景仅收录为长镜头制作的环境声。""")
    return tx
def build(source):
    bpy.ops.wm.open_mainfile(filepath=str(P/(source+'.blend')),use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    bpy.data.orphans_purge(do_recursive=True)
    assert not any(k.type=='FONT' for k in bpy.data.objects)
    for face in list(bpy.data.fonts):
        if face.filepath and face.filepath!='<builtin>':bpy.data.fonts.remove(face,do_unlink=True)
    s=bpy.context.scene;s.frame_set(1)
    shot=s.camera
    for o in bpy.context.selected_objects:o.select_set(False)
    bpy.context.view_layer.objects.active=shot
    shot.select_set(True)
    video=s.render
    configure(s,T(32),24)
    s.cycles.volume_step_rate=4.31
    s.cycles.volume_max_steps=81
    video.motion_blur_shutter=.326
    video.filepath='//云端之上_序列/Shot_'
    video.use_file_extension=True
    video.image_settings.media_type='IMAGE';video.image_settings.file_format='PNG'
    video.image_settings.color_mode='RGB';video.image_settings.color_depth='16';video.image_settings.compression=16
    video.threads_mode='AUTO'
    video.use_compositing=True
    for k,label in [(277,'阵雪 · 北侧塔间'),(511,'阵雪收束'),(736,'机阵转向'),(901,'同向喷流 · 机阵全景'),(1104,'终点 · 半球')]:
        s.timeline_markers.new(label,frame=k)
    s['航向联控']='在 14 号集合中调整「00   航向联控」。+Z 指向喷流，−Z 指向航行方向。'
    entry=guide()
    for screen in bpy.data.screens:
        for area in screen.areas:
            space=area.spaces.active
            if area.type=='TEXT_EDITOR':
                space.text=entry
                space.show_line_numbers=False;space.show_word_wrap=True
            if area.type=='VIEW_3D':
                space.camera=shot
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=16.
                space.region_3d.view_camera_offset=(0.,0.)
                space.overlay.show_overlays=False;space.show_gizmo=False
                space.shading.type='SOLID';space.shading.color_type='MATERIAL'
                space.shading.light='STUDIO'
                space.shading.show_cavity=True
                space.shading.cavity_type='SCREEN'
                space.shading.curvature_ridge_factor=1.52;space.shading.curvature_valley_factor=1.07
                space.shading.background_type='VIEWPORT'
                space.shading.background_color=(.018,.037,.064)
                space.shading.show_object_outline=False
    editor=s.sequence_editor_create()
    assert len(editor.strips)==0
    p0=proj.name+'/独立版声音/环境与机械.wav'
    loc=P/p0
    loc.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(P/'audio'/'Diegetic.wav',loc)
    st=editor.strips.new_sound('云端之上   /   风雪、机构与点火','//'+p0,1,1)
    st.show_waveform=True;st.color_tag='COLOR_05'
    s.use_audio=True;s.sync_mode='AUDIO_SYNC'
    video.ffmpeg.audio_mixrate=48000;video.ffmpeg.audio_channels='STEREO'
    video.use_sequencer=False
    assert st.frame_final_duration==1104
    assert 'FINISHED' in bpy.ops.file.pack_all()
    st.sound.name='云端之上 · 环境与机械 / 48 kHz'
    st.sound.filepath='//云端之上_剪辑工程/独立版声音/环境与机械.wav'
    assert st.sound.packed_file
    for im in bpy.data.images:
        if im.source!='FILE':continue
        assert im.packed_file,im.name
        name=im.filepath.replace(chr(92),'/').rsplit('/',1)[-1]
        assert name and Path(name).suffix in ('.jpg','.tif','.exr','.png','.hdr'),name
        original=im.packed_file.size
        im.filepath_raw='//textures/'+name
        for f in im.packed_files:f.filepath='//textures/'+name
        assert im.packed_file and im.packed_file.size==original
    print('PACKING',len(bpy.data.images),'images',len(s.objects),'objects',len(s.timeline_markers),'markers',flush=True)
    s.frame_set(1)
    bpy.context.view_layer.update()
    result=bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=False)
    assert 'FINISHED' in result
    print('SAVED',temp.stat().st_size,flush=True)
def audit(f):
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False)
    s=bpy.context.scene;camera=s.camera
    assert len(bpy.data.scenes)==1 and [x for x in s.objects if x.type=='CAMERA']==[camera]
    assert s.render.fps==24 and s.frame_start==1 and s.frame_end==1104
    assert s.render.resolution_x==1920 and s.render.resolution_y==1080
    print('CAMERA RENDER',s.render.use_sequencer,s.render.use_compositing,s.render.filepath,flush=True)
    assert not s.render.use_sequencer and s.render.use_compositing and s.render.filepath.replace(chr(92),'/')=='//云端之上_序列/Shot_'
    assert len(bpy.data.images)>=8 and not bpy.data.libraries
    assert s.cycles.min_transparent_bounces==12
    for im in bpy.data.images:
        if im.source=='FILE':
            assert im.packed_file and im.packed_file.size>0 and im.filepath.replace(chr(92),'/').startswith('//textures/')
            assert all(k.filepath.replace(chr(92),'/').startswith('//textures/') for k in im.packed_files)
            assert im.filepath.replace(chr(92),'/').rsplit('/',1)[-1]
            print('TEXTURE',im.name,im.packed_file.size,im.filepath,flush=True)
    external=list(bpy.utils.blend_paths(absolute=False,packed=False))
    print('PATHS',external,flush=True)
    assert len(bpy.data.sounds)==1
    st=next(k for k in s.sequence_editor.strips if k.type=='SOUND')
    assert st.sound.packed_file and st.sound.packed_file.size==(P/'audio'/'Diegetic.wav').stat().st_size
    assert all(k==st.sound.filepath or '环境与机械.wav' in k for k in external),external
    db=list(bpy.data.objects)+list(bpy.data.lights)+list(bpy.data.node_groups)+[m.node_tree for m in bpy.data.materials if m.node_tree]
    links=[dr for o in db if o.animation_data for dr in o.animation_data.drivers]
    assert all(dr.driver.is_simple_expression for dr in links)
    assert len(links)>200
    for k in (1,109,199,200,277,479,511,550,595,643,706,736,793,804,901,1041,1104):
        s.frame_set(k)
        assert s.camera==camera and all(dr.is_valid and dr.driver.is_valid for dr in links)
        p=DATA[k+1]
        assert p['frame']==k
        pos=np.asarray(camera.matrix_world.translation)
        forward=np.asarray(camera.matrix_world.to_3x3()@Vector((0.,0.,-1.)))
        assert np.linalg.norm(np.array(p['pos'])-pos)<2.0 and np.linalg.norm(forward-np.array(p['axes'][0]))<.000005
    print('CAMERA AND DRIVERS VERIFIED',len(s.objects),len(links),len(s.timeline_markers),flush=True)
    s.frame_set(1)
    flag=bpy.ops.sound.mixdown(filepath=str(decode),check_existing=False,container='FLAC',codec='FLAC',channels='STEREO',format='S24',mixrate=48000)
    assert 'FINISHED' in flag
    print('PACKED SOUND TEST',decode.stat().st_size,flush=True)

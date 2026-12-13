from pathlib import Path
import bpy,os,sys,math,time
sys.path.insert(0,os.path.dirname(__file__))
from shoot import *
import stage,studio,controls
def paths(s):
    for im in bpy.data.images:
        if im.type in ('RENDER_RESULT','COMPOSITING') or im.source in ('GENERATED','VIEWER'):continue
        if not im.packed_file:
            im.pack()
        if im.packed_file:
            name=im.filepath.replace(chr(92),'/').split('/')[-1]
            assert name
            for pf in im.packed_files:pf.filepath='//'+name
            im.filepath_raw='//'+name
            print('PACKED',im.name,name,im.packed_file.size,flush=True)
def layout(s,stamp=False):
    bpy.context.window.scene=s
    # Prepared primary model view, all measurement grids and scene tools in metres
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active
                v.clip_start=1.
                v.clip_end=420000.
                v.overlay.show_overlays=False
                v.overlay.grid_scale=1000.
                v.overlay.show_floor=True
                v.overlay.show_cursor=False
                v.overlay.show_extras=False
                v.overlay.show_relationship_lines=False
                v.show_gizmo=False
                v.show_region_ui=False
                v.show_region_toolbar=False
                v.camera=s.camera
                window=v.region_3d
                window.view_rotation=s.camera.matrix_world.to_quaternion()
                window.view_location=(0,0,4350)
                window.view_distance=35342
                window.view_camera_zoom=22.
                window.view_camera_offset=(0.,0.)
                window.view_perspective='CAMERA'
                v.shading.type='SOLID'
                v.shading.color_type='MATERIAL'
                v.shading.light='STUDIO'
                v.shading.studio_light='studio.sl'
                v.shading.show_cavity=True
                v.shading.cavity_type='SCREEN'
                v.shading.curvature_ridge_factor=1.34
                v.shading.curvature_valley_factor=1.58
                v.shading.background_type='VIEWPORT'
                v.shading.background_color=(.016,.03,.043)
                v.shading.show_object_outline=False
                v.shading.show_specular_highlight=True
                if screen.name=='Modeling':
                    window.view_perspective='PERSP'
                    v.lens=51.
                    window.view_location=(0,0,6230)
                    window.view_distance=17240
                    window.view_rotation=(Vector((0,0,6200))-Vector((6530,14120,13240))).to_track_quat('-Z','Y')
                    v.show_region_toolbar=True
                if screen.name=='Animation' and a.width<800:
                    window.view_perspective='ORTHO'
                    window.view_location=(0,0,2940)
                    window.view_distance=27460
                    window.view_rotation=Vector((0,0,-1)).to_track_quat('-Z','Y')
            elif a.type=='PROPERTIES' and screen.name=='Layout':
                try:a.spaces.active.context='SCENE'
                except:pass
            elif a.type=='OUTLINER' and screen.name=='Layout':
                a.spaces.active.show_restrict_column_render=True
                a.spaces.active.show_restrict_column_viewport=True
            elif a.type=='TEXT_EDITOR':
                a.spaces.active.text=bpy.data.texts.get('00  机组说明书')
                a.spaces.active.show_line_numbers=False
                a.spaces.active.show_word_wrap=True
    # The text page is an in-file readme; the model uses no auto-run scripts.
def guide(s,ss):
    line='─'*41
    tx=bpy.data.texts.new('00  机组说明书')
    tx.write(f"""苏拉威西三号    /    行星发动机
《流浪地球》第一部 · 转向型外观重建
{line}

界面上方可切换「机组总览」「成片预览」「喷口细节」「工程说明」。
在「成片预览」图像选择菜单中切换全景、仰视、装配和热端，按 Home 适应窗口。

01    成片场景
F12 渲染当前机位。默认第 84 帧，24 帧/秒，1 至 168 帧共 7 秒。
选择 H 环拍后播放时间轴，可随摄影机绕行并下降。云层、束流与细丝随时间变化。
机位 L、M、N 对准第七条内桥。该桥配有独立的六轴车队动画和路面材质，其他车列为静态布景。
机位 F 从喷口上方看向聚变井，可将「离子束功率」调到 0.068，观察点火前的余辉。
数字小键盘 0 进出相机视图。滚轮缩放，中键环绕查看。
在大纲视图的「10   机位」集合选择相机，再按 Ctrl + 数字小键盘 0 切换。
实体模式用于轻量检查。辉光、云雾、热斑、天空反射在 Cycles 渲染中呈现。
场景属性 → 自定义属性有 5 个联动数值，初始均为 1。
将「离子束功率」设为 0 可看清分流脊和聚变井。关闭「热端余辉」可冷却井口。
五层体积云在视窗自动降采样。最终渲染使用完整密度场。
默认成片分辨率 3840 × 2160，Cycles GPU 渲染。可在「输出属性」调低百分比快速试光。
如果未启用 GPU，请在 Blender 偏好设置的系统选项中选择 Cycles 计算设备。

02    机体检查
从右上方的场景下拉菜单切换。已隔离风雪、喷流、远山及外围转运站。
机体与成片场景共用网格和基础材质，修改也会同步。
S1 轴测，S2 立面，S3 俯视，S4 喷口，S5 液压支座。
若要单独编辑某一路的重复件，请先为它建立单用户网格副本。

03    点火短片
在右上方的场景菜单中选 03，按空格播放。24 帧/秒，共 384 帧，时长 16 秒。
时间线标记会切换相机。镜头覆盖内桥车队、执行器、聚变井、喷流和全景环拍。
第 1、61、109、157、217 帧分别是五个镜头的起点。
成片的离子束由场景 03 的「点火时序」独立控制。其余四项美术控制与场景 01 共用。
时间线含立体声，使用原创程序合成的风雪、地勤及点火声。完整画面请播放配套 MP4。
Ctrl + F12 将短片输出至本工程旁 Sequence 目录，格式为 1920 × 1080 的 PNG 序列。
音频已打包。视频序列编辑器还保留同名 WAV 的相对路径，移动工程时建议一并保留。

04    尺寸和边界
场景采用公制，1 Blender 单位等于 1 米。轴心为 X=0，Y=0，地面标高 Z=0。
环坝地脚外径 32,570 m，喷口最高点 8,614 m，发射器外接圆直径 10,303 m。
坝顶主体标高约 600 m，内桥路面标高约 700 m。埋入地基的桥桩不计入机身高度。
外部高架、场站、山脉与特效远超环坝范围，不计入机体直径。
七条主支腿和七条主桥廊相间排列，桥下联动装置、作业车列、支座和内井均为独立几何。
主要扇区使用关联网格，按功能集合整理。装甲、散热部件和雪岭均可独立调整。
金属分块贴图和天空环境均封装在文件内，无外部模拟缓存或插件依赖。

05    制作依据
取自 MOREVFX《流浪地球》视效解析 Part 10 苏拉威西三号组装尺寸与视图。
https://www.morevfx.com/showcase/流浪地球/
参考概念艺术指导张勃访谈与公开视觉设计。
https://www.digitaling.com/articles/103410.html
本工程为独立重建。局部结构、转运站、灯具配置、冰原、气流和镜头按公开画面推定。
离子柱仅模拟取景范围内的近地段。所有特效服务于影视效果，没有工程仿真含义。
""")
    tx.cursor_set(0,character=0)
    for obj in [s,ss]:
        obj['环坝直径（米）']=32570.
        obj['喷口标高（米）']=8614.
        obj['发射器外径（米）']=10303.
        obj['尺寸参考']='MOREVFX · 流浪地球 / Part 10 · 发动机的组装'
        obj['建模说明']='独立重建。局部细节根据公开资料推定。参阅文本《00  机组说明书》。'
def make(dest):
    s,cams=stage.stage(cloud=True)
    s.name='01  /  苏拉威西三号  ·  点火'
    s.render.filepath='//Sulawesi_03_'
    s.cycles.adaptive_threshold=.013
    s.cycles.adaptive_min_samples=12
    s.cycles.samples=80
    import roadset
    roadset.attach(s)
    controls.validate(s,controls.apply(s))
    ss,cc=studio.studio(s)
    ss.camera=cc['ax']
    cc['up'].rotation_euler=(0,0,0)
    cc['rim'].data.ortho_scale=13100
    import cut
    cut.make(s)
    guide(s,ss)
    layout(s)
    import gallery
    gallery.attach()
    paths(s)
    for co in sorted(list(s.collection.children),key=lambda v:v.name):
        s.collection.children.unlink(co)
        s.collection.children.link(co)
    s.frame_set(84)
    s.camera=cams['hero']
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print('MASTER SAVED',dest,flush=True)
    return s
if __name__=='__main__':make(work/'master.blend')

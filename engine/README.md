# 苏拉威西三号转向发动机 · 重建源码

配套的 .blend 已可直接打开。这个目录用于改动几何、灯光或镜头的生成规则，并从一份空白场景重新生成工程。所有机件、冰原、体积场、镜头与材质均由代码构建。包内不含电影原始资产或剧照。

## 重新生成模型

1. 检出整个仓库或解压 Release 中的重建源码包。保留 build_engine.py 与 src、assets 的相对位置。
2. 在 build_engine.py 所在目录中打开 PowerShell，运行下方命令。其他 Windows 电脑可替换 Blender 安装路径。
3. 在“重建结果”中新建的时间戳目录内打开工程。上一次生成的文件保持不变。

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup --python-exit-code 1 --threads 8 --python .\build_engine.py
```

使用 Windows 版 Blender 5.3。脚本通过 Blender 自带的 Python 和 NumPy 构建模型。机身与道路上的字样由 Windows 字体 Dengb.ttf、arialbd.ttf 转为网格。第一次生成无需下载资源，无需安装模型插件。重建时使用独立后台进程，不会更改当前打开的 Blender 窗口。

重建命令只生成工程与配套音轨。用 F12 重新渲染选中的机位。场景 03 的 Ctrl + F12 会在工程旁的 Sequence 目录写入 384 张 PNG，可将同目录 WAV 与图片序列按每秒 24 帧合成。内置“成片预览”使用交付时的四张图，修改模型后可以自行重新渲染并替换 assets 里的 gallery 图片。

## 生成模块

| 模块 | 主要作用 |
| --- | --- |
| model.py、kit.py | 创建公制场景、基础网格、旋转阵列与关联副本 |
| engine.py、micro.py | 喷口分瓣、热端、内井、转台、管线与机身标记 |
| clamps.py、legs.py、shaft.py | 液压转向机构、七组承力结构与点火主轴 |
| dam.py、roadset.py | 环坝、内外桥梁、场站和第七条内桥的动态车队 |
| terrain.py | 风蚀雪脊、山地径流侵蚀和坝内冰原 |
| surface.py、effects.py、weather.py | 工业材质、体积喷流、近地散射和几何节点云层 |
| stage.py、practicals.py、shoot.py | 取景、主光与作业灯、合成和 Cycles 参数 |
| studio.py、controls.py、cut.py | 无雾机体检查、控制属性、点火曲线和五段切镜 |
| project.py、gallery.py | 组装场景、嵌入预览、设置界面与打包资源 |

## 可修改范围

- 机身按米建模。世界原点为环坝中心，Z 轴竖直向上。公制地面为 Z = 0。
- 总装外径 32,570 m，高 8,614 m。发射器连同转向机构的外接圆直径为 10,303 m。地基和外部高架不计入这些尺寸。
- 想改变单个桥段或支腿时，先确认是否需要把关联网格设为单用户。改动生成规则时保持相邻部件的接口一致。模型没有统一改变所有尺寸的单一参数。
- assets 含预计算的 8K 天空、两张分块材质图、四张本工程渲染预览和 48 kHz 立体声音轨。重建时直接读取它们。
- extras 提供绘制材质通道、积分天空光和合成声场的开发源文件。它们独立于模型构建过程。atlas.py 用到 NumPy 与 Pillow，overcast.cpp 使用 C++17 与 OpenMP，score.py 使用 NumPy 与 SciPy。声场脚本生成的原始音频需再调整电平，交付 WAV 已完成混音。

## 参考

总装尺度及构成参照 [MOREVFX《流浪地球》视效解析第十部分](https://www.morevfx.com/showcase/%E6%B5%81%E6%B5%AA%E5%9C%B0%E7%90%83/)。外观比例还参考了[概念艺术指导张勃的公开访谈](https://www.digitaling.com/articles/103410.html)。局部结构、灯光、气象与声场均为独立重建与创作。

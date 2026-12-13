# 云端之上 · 苏拉威西三号

![从雪原上空俯瞰苏拉威西三号行星发动机](docs/cover.jpg)

从七号桥上的重载车起步，镜头沿着支腿后撤，穿过暴雪和云层。在喷口旁加速后，单台发动机缩成地球表面的一点蓝光。

这个 Blender 项目参考了《流浪地球》的行星发动机设计。模型、机械联动、气象效果和镜头均为独立制作。主体中位高度为 8,614 米，环坝外径为 32,570 米。画面采用 1920 × 1080、24 帧/秒。

## 从哪里开始

- **改模型**　[发动机重建说明](engine/README.md) · [构建入口](engine/build_engine.py) · [几何与材质](engine/src)。完整检出仓库即可生成总装、检查和点火场景。
- **研究运镜**　[镜头轨迹](flight/flightplan.py) 定义位置、俯仰、滚转和焦距。[时间采样表](flight/path.json) 包含 1,104 帧和首尾各两帧的运动模糊余量。
- **研究声音**　[环境声合成](flight/soundtrack.py) 按镜头位置生成运输车、风雪、机械、喷流和轨道环境五条音轨。它们可以单独使用。

## 一镜到底

![七号桥、风雪、破云、贴束、机阵与半球](docs/orbit.jpg)

| 时间 | 镜头 |
| --- | --- |
| 00:00 | 贴近 21 号车，沿桥面后撤 |
| 00:09.6 | 俯看北侧支腿，穿过横向暴雪 |
| 00:22.2 | 进入云层，越过喷口边缘 |
| 00:25.6 | 聚变井和离子束显现 |
| 00:29.4 | 贴着离子束上升，地平线出现 |
| 00:33.4 | 机阵铺开，喷流指向共同的后方 |
| 00:40.6 | 镜头继续后移，露出半个地球 |

## 从零到点火

![从平面放样、结构搭建到分层渲染](docs/assembly.jpg)

装配段用模型重演搭建步骤。渲染段从白模与阴影开始，逐层加入材质、地形、灯光、体积云和喷流。

## 素材与署名

- 概念参考为电影《流浪地球》。尺度和结构参考见[重建说明](engine/README.md#参考)。
- 地表、云层与灯光分布来自 NASA Earth Observatory 的 [Blue Marble](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-topography/)、[地形与海深](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/topography-bathymetry-maps/)、[全球云图](https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/) 和 [Black Marble](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/)。星空采用 NASA SVS 的 [Deep Star Maps 2020](https://svs.gsfc.nasa.gov/4851/)。
- 《云端之上》配乐为阿鲲《开启新征程》。项目不包含电影参考视频和原曲 MP3。第三方作品的权利归各自权利人所有。


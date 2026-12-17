# 流浪地球 · Blender 工程

**[云端之上 · 苏拉威西三号](#云端之上--苏拉威西三号)**　·　**[太空电梯 · SEV-02](#太空电梯--sev-02)**

## 云端之上 · 苏拉威西三号

![从雪原上空俯瞰苏拉威西三号行星发动机](docs/cover.jpg)

**[一镜到底 · 46 秒配乐修订版](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/Above-the-Clouds-46s.mp4)**　·　[正片与花絮 · 113 秒](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/Above-the-Clouds-113s.mp4)　·　[从零到点火 · 76 秒](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/Making-of-76s.mp4)　·　[全部下载](https://github.com/yizhiclc/wandering-earth/releases/tag/v1.0.0)

从七号桥上的重载车起步，镜头沿着支腿后撤，穿过暴雪和云层。在喷口旁加速后，单台发动机缩成地球表面的一点蓝光。

这个 Blender 项目参考了《流浪地球》的行星发动机设计。模型、机械联动、气象效果和镜头均为独立制作。主体中位高度为 8,614 米，环坝外径为 32,570 米。画面采用 1920 × 1080、24 帧/秒。

### 下载工程

模型、动画与后期文件在 [v1.0.0](https://github.com/yizhiclc/wandering-earth/releases/tag/v1.0.0) 的附件中。仓库直接包含重建代码、发动机贴图和预览图。只看成片可以直接下载上方的 MP4。

| 用途 | 下载包 | 打开方式 |
| --- | --- | --- |
| 发动机总装与点火 | [01 · Engine](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/01-Engine.zip) · 182 MB | 打开 `苏拉威西三号_行星发动机.blend`，切换三个场景 |
| 46 秒长镜头 | [02 · Flight](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/02-Flight.zip) · 456 MB | 打开 `云端之上_一镜到底.blend`，按小键盘 0 看相机 |
| 装配与分层渲染 | [03 · Assembly](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/03-Assembly.zip) · 230 MB | 三个场景文件分别对应 40 秒装配、材质灯光和云雾喷流 |
| 合辑剪辑台 | 04、05、06、07、08 | `剪辑台_113秒.blend` 或对应的 Premiere XML |
| 红白题字版剪辑台 | 04、05、06、09 | `剪辑台_76秒_红白题字版.blend`，初版字幕再加 10 |
| 渲染图和历史版本 | [11 · 13 张大图](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/11-Stills.zip)、[12 · 试映](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/12-Screening.zip)、[13 · 旧版](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/13-Previous-cuts.zip) | 旧版保留了 46 秒原混音和 76 秒初版 |

**手动解压**时将选中的 ZIP 直接解压到同一目录。两个剪辑台放在 `云端之上_剪辑工程`，共用同一份 `Media`。不要给每个压缩包另套一层文件夹。04 内有三条时间线，只打开与所选分包匹配的一条。

**按需下载**可在仓库根目录用 Python 3.10 或更新版本运行以下任一命令，无需安装第三方库。

```shell
python get_project.py engine flight
python get_project.py edit113
python get_project.py edit76
python get_project.py all
```

脚本会核对 [SHA-256](SHA256SUMS.txt)，按 [文件清单](files.json) 解压到 `project/`。再次运行会跳过一致的文件，遇到已修改的文件会停下并保留原件。已手动下载附件时，使用 `python get_project.py edit113 --local 下载目录` 即可离线解包。用 `--dest` 指定输出目录，用 `--check` 只校验已解压的文件。

**Premiere Pro** 优先导入脚本生成的 `*.local.xml`。它按本机路径重建引用，原始 XML 使用相对路径。移动文件夹后可用同一命令加上 `--dest 新目录` 重建链接。如果手动导入 XML 后提示离线，请链接同级 `Media` 中的相应文件。题字和制图分别使用透明视频轨道。

**声音**　46 秒独立版含修订后的配乐混音和纯环境声两条可切换音轨。02 中的 `配乐与音效_修订版.wav` 与无字母版 `Flight.mov` 从首帧对齐。113 秒合辑使用单独的配乐剪辑，以便在地球弧光处转到装配段。

### 从哪里开始

- **改模型**　[发动机重建说明](engine/README.md) · [构建入口](engine/build_engine.py) · [几何与材质](engine/src)。检出完整仓库即可生成总装、检查和点火场景。
- **改动画**　[场景构建说明](docs/build.md) 包含长镜头、装配与分层渲染的重建步骤。
- **研究运镜**　[镜头轨迹](flight/flightplan.py) 定义位置、俯仰、滚转和焦距。[时间采样表](flight/path.json) 包含 1,104 帧和首尾各两帧的运动模糊余量。
- **研究声音**　[环境声合成](flight/soundtrack.py) 按镜头位置生成运输车、风雪、机械、喷流和轨道环境五条音轨。它们可以单独使用。

### 一镜到底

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

### 从零到点火

![从平面放样、结构搭建到分层渲染](docs/assembly.jpg)

装配段用模型重演搭建步骤。渲染段从白模与阴影开始，逐层加入材质、地形、灯光、体积云和喷流。

<details>
<summary>查看喷口联动与强风雪试镜</summary>

![喷口联动](docs/actuators.jpg)

![强风雪](docs/storm.jpg)

</details>

[喷口联动侧拍 · 9 秒](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/Nozzle-9s.mp4)　·　[点火短片 · 16 秒](https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/Ignition-16s.mp4)

### 素材与署名

- 概念参考为电影《流浪地球》。尺度和结构参考见[重建说明](engine/README.md#参考)。
- 地表、云层与灯光分布来自 NASA Earth Observatory 的 [Blue Marble](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-topography/)、[地形与海深](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/topography-bathymetry-maps/)、[全球云图](https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/) 和 [Black Marble](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/)。星空采用 NASA SVS 的 [Deep Star Maps 2020](https://svs.gsfc.nasa.gov/4851/)。
- 《云端之上》配乐为阿鲲《开启新征程》。项目不包含电影参考视频和原曲 MP3。第三方作品的权利归各自权利人所有。

---

## 太空电梯 · SEV-02

**[一镜到底 · 2K 正片](https://github.com/yizhiclc/wandering-earth/releases/download/sev-02-v1.0.0/SEV-02-Flight-2K.mp4)**　·　[幕后制作 · 2K 花絮](https://github.com/yizhiclc/wandering-earth/releases/download/sev-02-v1.0.0/SEV-02-Making-of-2K.mp4)　·　[正片 · 10-bit HEVC](https://github.com/yizhiclc/wandering-earth/releases/download/sev-02-v1.0.0/SEV-02-Flight-2K-10bit.mp4)　·　[全部下载与素材署名](https://github.com/yizhiclc/wandering-earth/releases/tag/sev-02-v1.0.0)

这个 Blender 工程参考了《流浪地球2》中的太空电梯。镜头跟随 02 号轿厢从海上发射场点火弹射，穿过云层，接入磁力牵引缆，最终抵达 36,000 公里高空的方舟空间站。正片全长 111.5 秒，画面为 2560 × 1066、24 帧/秒。

### 下载太空电梯工程

[sev-02-v1.0.0](https://github.com/yizhiclc/wandering-earth/releases/tag/sev-02-v1.0.0) 的四个工程包可独立解压，请保留各包内的目录结构。工程已在 Blender 5.3.0 下验证。[SHA-256 校验值](https://github.com/yizhiclc/wandering-earth/releases/download/sev-02-v1.0.0/SHA256SUMS.txt)

| 工程包 | 内容与打开方式 |
| --- | --- |
| [01 · 一镜到底](https://github.com/yizhiclc/wandering-earth/releases/download/sev-02-v1.0.0/01-SEV-02-Flight.zip) · 734 MB | 打开 `SEV-02_一镜到底_2K_v1.0.blend`。默认场景播放同目录的 MP4，切换到场景 B「02 工位至方舟」可编辑三维长镜头。 |
| [02 · 三维模型](https://github.com/yizhiclc/wandering-earth/releases/download/sev-02-v1.0.0/02-SEV-02-Models.zip) · 398 MB | 02 号轿厢、海上发射场和方舟国际空间站各有一个独立的 `.blend` 文件。 |
| [03 · 幕后制作](https://github.com/yizhiclc/wandering-earth/releases/download/sev-02-v1.0.0/03-SEV-02-Making-of.zip) · 648 MB | 打开 `SEV-02_幕后制作_剪辑.blend`，保留同级的 `素材` 文件夹。包内另附 SRT 字幕和章节表。 |
| [04 · 封面排版](https://github.com/yizhiclc/wandering-earth/releases/download/sev-02-v1.0.0/04-SEV-02-Covers.zip) · 122 MB | 包含 B 站和抖音共六张封面，两个平台的 Blender 排版工程分别放在各自的 `制作文件` 目录。 |

花絮剪辑与封面排版使用微软雅黑粗体、Impact 和 Bahnschrift。

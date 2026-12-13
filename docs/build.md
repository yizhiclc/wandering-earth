# 场景重建与镜头检查

使用 Windows 版 Blender 5.3。直接打开已发布的工程无需安装 Python 包。若要更改生成规则，可以用仓库里的 Python 源码重建场景。下面的命令从仓库根目录运行。

## 取回场景

```powershell
python get_project.py engine flight assembly
```

这会在 `project` 下还原已打包的模型、长镜头和三份装配与渲染工程。检查长镜头时，用小键盘 0 进入相机视图，在时间线上跳到第 511 帧看风雪、第 643 帧看喷口、第 901 帧看机阵。用 F12 观察材质和体积光。场景里有一条纯环境音效轨，带配乐的版本见独立版声音目录与 MP4。

## 重建几何与场景

根据实际安装位置调整 Blender 路径。以下命令使用独立后台进程，在新目录里保存结果。输入文件保持不变。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python engine/build_engine.py
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python rebuild_scenes.py -- assembly
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python rebuild_scenes.py -- flight
```

每条命令均可单独执行。

| 命令 | 输入 | 输出 |
| --- | --- | --- |
| `engine/build_engine.py` | 仓库内的几何脚本、烘焙贴图和 Windows 字体 | `engine/重建结果/<时间>/` 下的三场景总装工程和点火声 |
| `rebuild_scenes.py -- assembly` | 01 的总装工程 | `rebuild/assembly_<时间>/` 下的装配、材质灯光和云雾喷流工程 |
| `rebuild_scenes.py -- flight` | 01 的总装工程，02 内嵌的 5 张地球与星空贴图，以及独立环境声 | `rebuild/flight_<时间>/` 下的长镜头工程与环境声 |

总装生成用到等线粗体和 Arial Bold，长镜头的车身文字还用到 Impact。重建脚本默认读取 `project` 目录。要把改过的总装用于长镜头或花絮，可在另一个目录中放置同名总装文件和所需输入，然后在命令末尾加 `--project 目录`。文件夹名含空格时请用引号包住路径。各步骤的源文件保留在 [engine](../engine)、[flight](../flight) 和 [assembly](../assembly)。

## 调整镜头和喷流

- [flightplan.py](../flight/flightplan.py) 计算位移、镜头姿态与焦距。[path.json](../flight/path.json) 已保留发布时的结果。编辑轨迹后，用安装了 NumPy、SciPy 的 Python 运行 `python flight/flightplan.py`，再重新构建长镜头。该命令会改写采样表。
- [convoy.py](../flight/convoy.py)、[squall.py](../flight/squall.py) 和 [sleet.py](../flight/sleet.py) 处理车队、贴近摄影机的雪粒与支腿附近的风雪。云层与喷口由 [strata.py](../flight/strata.py) 和 [breach.py](../flight/breach.py) 控制。
- [steering.py](../flight/steering.py) 与 [joint.py](../flight/joint.py) 控制喷口偏转和推杆联动。[grid.json](../flight/grid.json) 保存 268 个点位。在 Blender 的第 14 号集合中搜索“航向联控”，本地 +Z 轴代表喷流方向。
- [finalpreset.py](../flight/finalpreset.py) 保留了各镜头高度对应的采样参数。成片分阶段渲染，早期地面段使用过较轻的场景版本。重渲染完整场景时，个别细节可能有差异。需要原有画面时直接使用 07 的 `Flight.mov`。
- [soundtrack.py](../flight/soundtrack.py) 与 [sonic.py](../flight/sonic.py) 生成五组环境声音。运行 `python flight/soundtrack.py` 需 NumPy、SciPy 和 SoundFile，输出到 `flight/dubs`。运行前请备份该目录中自己修改过的同名音频。

## 重剪和校验

```powershell
python get_project.py edit113
python get_project.py edit76
python get_project.py edit113 edit76 --check
```

113 秒工程含三条画轨和八条音轨。两份 76 秒工程各有三条画轨和三条音轨。初版的图文轨使用 10 号包。Premiere 导入时选择与版本同名的 `.local.xml`。Blender 剪辑台使用相对路径，移动时请一起移动 `Media` 文件夹。旧版 PDF 中提到的宣传片剪辑台和素材，在此发布包中统一放入 `云端之上_剪辑工程`。

发布前已在空目录还原全部文件，并用 Blender 5.3 核对 8 个工程的场景、媒体和内嵌资源。三条导入时间线通过了 OpenTimelineIO 的解析、时长和本地媒体路径校验。没有在 Premiere Pro 内实机试导。

[返回项目首页](../README.md)

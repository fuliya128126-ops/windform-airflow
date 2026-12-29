# 风的形状 · Windform

**10 秒单镜头产品广告**　·　1920 × 1080　·　24 fps　·　立体声　·　Blender 4.5.17 LTS

[下载高清成片](https://raw.githubusercontent.com/fuliya128126-ops/windform-airflow/main/07_output/Windform.mp4)　｜　[轻量小样](https://raw.githubusercontent.com/fuliya128126-ops/windform-airflow/main/08_preview/SH010_preview.mp4)　｜　[下载完整工程 ZIP](https://github.com/fuliya128126-ops/windform-airflow/archive/refs/heads/main.zip)　｜　[核对清单](manifest.json)

磁环轻响，风嘴闭合。暗红缎带先扬起，随即水面下陷，水冠和金砂升入光中。水珠悬停的片刻，相机仍向前穿行。镜头回转，水滴落回池面，机械光圈打开，露出整机。

![风嘴吸合、红缎受风和水滴悬停的八个关键帧](08_preview/action.png)

## 动作定位

| 帧号 | 画面与声音 | 复核入口 |
| --- | --- | --- |
| 1–64 | 磁吸环与风道特写。第 52 帧间距 12 mm，第 64 帧接缝合拢，磁吸声在 2.625 秒进入。 | [吸合前](04_render/SH010/0052.png) · [吸合后](04_render/SH010/0064.png) |
| 65–120 | 第 80 帧电机启动，缎带从支架处顺风扬起。第 92 帧风压到达水面。 | [启动](04_render/SH010/0080.png) · [扬起](04_render/SH010/0096.png) · [水冠](04_render/SH010/0120.png) |
| 121–170 | 水滴、金属薄片与金砂升起，144–170 帧悬停，镜头从中穿过。 | [穿越](04_render/SH010/0149.png) |
| 171–240 | 水珠恢复运动。第 180 帧起风力减弱，190–221 帧机械光圈打开。两颗水滴先后在第 211、223 帧触水。 | [回转](04_render/SH010/0180.png) · [落幅](04_render/SH010/0240.png) |

## 打开与修改

1. 完整解压并保留相对目录。下载包较大，建议预留 6 GB 以上磁盘空间。只看片可单独下载 [Windform.mp4](07_output/Windform.mp4)。
2. 在 Blender 4.5.17 LTS 打开 [SH010.blend](01_project/SH010.blend)。按数字键盘 0 进入相机视图。场景只有一个镜头。模型、材质、灯光、相机、机械部件及其动画都在主工程内，无角色骨骼和外部链接库。通过 Nozzle、Wind、Ribbon 检查风嘴、风场和缎带。机械运动使用物体层级与关键帧。
3. 主工程读取 [03_cache](03_cache/) 下的 14 份 PC2。拖动时间轴即可复现，常规查看无需执行脚本。布料原始模拟在 [SilkLab.blend](03_cache/SilkLab.blend)。调整风场后需按 [重算说明](03_cache/说明.md) 重新烘焙并替换对应缓存。
4. Cycles 采样 12，AgX / Medium High Contrast，曝光随镜头变化。渲染路径为 `//../04_render/SH010/`，1–240 帧，16 位 RGB PNG。先复制工程再重渲，避免覆盖交付帧。
5. 打开 [Edit.blend](05_edit/Edit.blend) 试听或重导。第 1 通道为已调色的 PNG 序列，第 2 通道为立体声混音，第 3–9 通道为默认静音的分轨。编辑声音时先静音第 2 通道，再开启需要的分轨。详见 [声音说明](06_audio/声音说明.md)。无外部剪辑工程。正式版使用同一帧序列和混音编码，Blender 内直接重导可能存在编码差异。

## 验收索引

- [分镜表](shotlist.csv) · [首中尾](08_preview/contact.png) · [同帧复渲](08_preview/rerender.png) · [缎带侧视轨迹](08_preview/ribbon.svg) · [动作曲线](08_preview/motion.svg) · [逐帧数值](08_preview/motion.csv) · [实测结果](08_preview/checks.txt)
- [创作及权属链](02_assets/rights/01_创作及权属链说明.md) · [素材 BOM](02_assets/rights/02_第三方素材BOM.csv) · [文件与授权附件（待签）](02_assets/rights/03_文件与授权附件-待签.md) · [来源与许可依据](02_assets/rights/04_来源与许可依据.md)

本项目含 AI 辅助制作及生成式器乐。公开存放便于下载、复核与验收，后续使用范围见权利文件及双方有效约定。

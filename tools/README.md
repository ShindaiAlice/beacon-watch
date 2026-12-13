# tools/

| 脚本 | 用途 | 依赖 |
|---|---|---|
| `check_content.py` | 校验 `data/` 的塔/敌人/地图/波次是否合法、互相引用一致，并检查素材命名 | 无（Python 3.10+） |
| `../素材方案/tools/build_assets.py` | 生成 64px 瓦片样例、网格验收图、迷雾效果图、素材来源表 | numpy / pillow / openpyxl |
| `../素材方案/tools/build_cartoon.py` | 生成卡通风 22 张（路线 C） | numpy / pillow |
| `../素材方案/tools/stage_A.py` | 把路线 A 的解压结果按项目命名归位 | pillow |
| `../素材方案/tools/build_audio_plan.py` | 生成音乐音效采集执行单 | openpyxl |

## check_content.py 检查什么

1. **塔**：`id` 唯一且以 `tower_` 开头、等级从 1 连续、伤害逐级递增、射程不下降、末级 `upgradeCost` 为 `null`、`attack.type` 合法
2. **敌人**：`id` 唯一、`hp/speed/leak` 为正、`traits` 在白名单内
3. **地图**：`tiles` 行数/列数与 `width`/`height` 一致、字符合法、`gate` 落在 `E` 上、路径折点与线段经过的每一格都可通行、折点只能是水平或垂直线段
4. **波次**：`map` 存在、引用的敌人与路径存在、`at` 不减、`count` 为正整数
5. **素材**：文件名全小写、前缀符合 `tile_` / `obj_` / `unit_` / `mm_` / `ui_`

## 退出码

- `0` 全部通过
- `1` 有错误（CI 会红）

## 常用命令

```bash
python tools/check_content.py            # 静默通过
python tools/check_content.py --verbose  # 附带检查项数量与警告
```

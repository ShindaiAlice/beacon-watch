# 美术与音频素材许可 / Asset License

本仓库采用 **「代码 MIT + 素材各自许可」** 的双层授权结构：代码用 [MIT](LICENSE)，素材按下列条款。

如果你只想用代码搭自己的游戏，你只需要遵守 MIT。  
如果你要用到 `Assets/` 下的美术，请先读完这一页。

---

## 1. 第三方素材（必须署名 + 传染性）

| 目录 / 文件 | 来源 | 作者 | 许可 | 使用方式 |
|---|---|---|---|---|
| `Assets/Art/Tiles/terrain/`<br>`Assets/Art/Tiles/minimap/` | [Seamless 64px RPG Tiles](https://opengameart.org/content/seamless-64px-rpg-tiles) | CodeSpree | **CC BY-SA 4.0** | 原样使用（仅调色 / 裁切） |
| `Assets/Art/Tiles/object/` | [Top-down RPG Assets](https://opengameart.org/content/425-free-top-down-tiled-rpg-assets) | CodeSpree | **CC BY-SA 4.0** | 原样使用（仅调色 / 裁切） |
| `Assets/Art/Tiles/_mapping.csv` | 本项目整理 | 本项目贡献者 | MIT | — |

**CC BY-SA 4.0 的两个义务，请务必理解：**

1. **署名（BY）**：转载或分发这些图片时，必须保留作者名、来源链接与本许可声明。
2. **相同方式共享（SA，有传染性）**：如果你**改编**（重绘、大幅修改）这些素材，你的改编成果也**必须**以 CC BY-SA 4.0 释出。

> 本项目对上述素材只做「原样使用 + 统一调色」，按 CC 官方解释这属于**复制**而非**改编**，因此**不会**传染到你自己的代码和原创美术。
> 但如果你把地形图大幅重绘并发布，那部分重绘必须沿用 CC BY-SA 4.0。

**想完全避开传染性**：把 `Assets/Art/Tiles/` 整个目录替换成你自己的美术即可，代码和数据结构不受影响。

---

## 2. 原创素材

| 目录 | 作者 | 许可 |
|---|---|---|
| `Assets/Art_Cartoon/`（22 张卡通瓦片与单位） | 本项目作者自绘 | **CC BY-SA 4.0** |

自绘部分同样以 CC BY-SA 4.0 释出，理由是：它与第 1 节的 CC BY-SA 素材**同文件名、可互换**，若采用不同许可会造成「换皮后许可状态不明」的混乱。作者保留对这些原创作品另行授权的权利。

---

## 3. 音频

见根目录 [`CREDITS.md`](CREDITS.md) 与 `素材方案/烽火守望_音乐音效_*.xlsx`。音频尚未入库；入库前每一条都必须补齐「作者 + 来源 URL + 许可」，未补齐的不接受 PR。

---

## 4. 逐项署名表

完整的「文件名 → 源文件 → 尺寸 → 用途」对照在：

- [`Assets/Art/Tiles/_mapping.csv`](Assets/Art/Tiles/_mapping.csv)
- [`CREDITS.md`](CREDITS.md)
- [`docs/assets-pipeline.md`](docs/assets-pipeline.md)

---

## 5. 你作为使用者要做什么（最短版）

```
再分发 / 商用 / 二次创作 → 保留 CREDITS.md 与 LICENSE-ASSETS.md，并在你的作品里注明：
  "Art: CodeSpree (CC BY-SA 4.0) via Beacon Watch"
只用代码 → 只需保留 MIT 声明
```

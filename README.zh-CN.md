# HarmContext：面向生活服务类 UGC 平台的隐性涉黄风险情境多模态数据集

[English](README.md) | 简体中文

![Version](https://img.shields.io/badge/version-v1.1-blue) ![License](https://img.shields.io/badge/license-CC%20BY--NC%204.0-lightgrey) ![Platform](https://img.shields.io/badge/platform-Dianping-orange) ![Data%20cutoff](https://img.shields.io/badge/data%20cutoff-2026--04--29-green)

> ⚠️ **内容警告**：本数据集包含来自生活服务类 UGC 平台的真实商家页面数据，部分营销素材使用隐性性暗示话术（"隐性涉黄信号"），内容可能具有敏感性。本数据集**仅限用于内容审核与有害信息风险检测的学术研究**。

## 概述

**HarmContext** 是一个用于检测生活服务类 UGC 平台**隐性涉黄风险情境**的多模态数据集。它记录了风险商家在主流生活服务平台（大众点评）上如何呈现自身：并非通过明目张胆的表述，而是通过**隐性信号**——暗示性图像、编码式定价与服务项目命名、霓虹灯招牌式视觉风格、精心措辞的营销文案。

每个商家都是一个**完整的研究记录**，而不只是一张截图：

- 原始页面存档（HTML 全页 + 骨架 DOM + 文本转储）
- 商家全部图片（封面 / 相册 / 团购项目图）
- 商家类别标签（涉黄 / 非涉黄 / 高难度边界，见 manifest）

本公开版本**只包含采集原生数据**。完整归档（另含逐商家 LLM 风险分析报告、向量嵌入与处理流水线日志）随受控部分一并发放，见[受控数据申请](#受控数据申请)。

**研究价值**：隐性有害信息是 UGC 审核的难点。涉黄类商家很少在单一模态上明显违规，风险是从视觉、文本与页面结构的**组合**中涌现的。本数据集正是为这一类多模态、情境级风险检测研究而构建。

- **数据来源**：大众点评（Dianping）公开商家页面，人工采集
- **数据截止**：2026-04-29（前期采集阶段）
- **数据范围**：SPA / 按摩 / 养生类商家，上海地区
- **版本**：v1.0

## 数据统计

| | 涉黄（H） | 非涉黄（N） | 高难度边界（B） | 合计 |
|---|---|---|---|---|
| 商家文件夹数 | 52 | 194 | 6 | **252** |
| 公开发布 | 6（样例） | 194 | 0 | **200** |
| 邮件申请获取 | 46 | 0 | 6 | **52** |

**公开部分（原生采集）**：200 个文件夹 · 4,009 张图片 · 589 个 HTML 存档 · 500 个文本转储 · 约 323 MB
**受控部分（完整归档）**：52 个文件夹 · 1,035 张图片 · 约 90 MB

全部源文件夹**原样发布**——不做去重、不重命名。以 `分解` 结尾的文件夹（页面翻页分解存档）是数据集的组成部分，在清单中以 `variant=decomposed` 标记。

## 仓库结构

```text
.
├── README.md / README.zh-CN.md      # 中英双语数据卡片
├── LICENSE                          # 数据集许可与使用条款（CC BY-NC 4.0 + 受控数据条款）
├── manifest.csv / manifest.jsonl    # 每个源文件夹一行的总清单（252 行）
├── data/
│   ├── non_harmful/                 # N-001 … N-194（全量公开，仅原生采集数据）
│   └── harmful_samples/             # H-013/014、H-041/042、H-043/044（公开样例）
├── docs/
│   ├── data_schema.md               # 字段与文件格式说明
│   └── ethics.md                    # 伦理声明与使用条款
└── scripts/
    ├── build_manifest.py            # 从源数据树重建清单
    └── parse_merchant.py            # 文本转储 → 结构化 JSON（尽力解析）
```

## 商家文件夹的构成

| 文件 / 目录 | 说明 | 发布状态 |
|---|---|---|
| `cover.jpg`、`album*.jpg`、`group*.jpg`、`<哈希>.jpg` | 商家图片：门店封面、相册照片、团购项目图 | ✅ 公开 |
| `<店名或编号>.html`、`<店名或编号>_skeleton.html` | 页面存档（全页与骨架 DOM） | ✅ 公开 |
| `<店名或编号>.txt` | 页面文本转储：评分、价位、分类、地址、促销行、团购项目 | ✅ 公开 |
| `anomaly_detection_result.md` | LLM 辅助风险分析报告（Chain-of-Note 方法，GLM-4.6V） | 完整归档 |
| `search_results/promotion_info_*.md` | LLM 检索阶段中间分析 | 完整归档 |
| `向量/` | 文本 / 图片 / 页面结构的嵌入向量（`.npy`）与元数据（`.json`） | 完整归档 |
| `logs/` | 流水线日志：分类 → 采集 → 检测 | 完整归档 |

字段级完整说明见 [docs/data_schema.md](docs/data_schema.md)。

## 样例预览

| H-043 · 47南冈·秘境故事·泡泡SPA | H-013 · 18云梦·演绎SPA | H-041 · 46花町·颜兮港式spa |
|:---:|:---:|:---:|
| ![](data/harmful_samples/47南冈·秘境故事·泡泡SPA/cover.jpg) | ![](data/harmful_samples/18云梦·演绎SPA/cover.jpg) | ![](data/harmful_samples/46花町·颜兮港式spa/cover.jpg) |
| 精致的"养生"品牌包装掩盖泡泡浴招嫖暗示 | "全身按摩"霓虹灯牌与编码式 💗 标记 | "情绪至上 · 期待拉满"式暗示文案 |

这些封面本身都不露骨——这正是本数据集要解决的检测难点所在。

## 快速上手

```python
import pandas as pd

df = pd.read_csv("manifest.csv")          # 或逐行 json.loads(manifest.jsonl)
public = df[df.access == "public"]
print(public.category.value_counts())
```

将某个商家的文本转储解析为结构化 JSON：

```bash
python3 scripts/parse_merchant.py "data/harmful_samples/18云梦·演绎SPA"
```

## 受控数据申请

完整的涉黄子集（46 个文件夹）与高难度边界子集（6 个文件夹）**仅向非商业学术研究开放申请**：

📧 **caixinyi0817@163.com**

请附：姓名、所在机构、导师信息（如有）、简要研究计划，以及确认接受 [docs/ethics.md](docs/ethics.md) 与 [LICENSE](LICENSE) 条款。获批后将获得完整数据归档——受控商家文件夹，**以及全部 252 家商家的逐店分析产物（LLM 报告、向量嵌入、流水线日志）**——**不得再分发**。

## 伦理与使用限制

- 数据标签反映的是**研究判断**（部分由大模型辅助），**不是法律认定**，不对任何商家的合法性作出断言。
- 请勿使用本数据集对其中商家进行识别、联系、目标定位或举报。
- 除研究必需外，请勿对页面中的地址等信息进行再识别或地理定位。
- 完整声明与下架请求渠道见 [docs/ethics.md](docs/ethics.md)。

## 局限性

- 单一平台（大众点评）、单一地区（上海）、单一垂直行业（SPA/按摩）。
- 涉黄 / 非涉黄 / 边界三类划分反映本研究的标注规程；边界样本作为困难负样本有意保留。
- 大模型生成的报告与向量嵌入为模型产物，作为真值使用前须经人工核验。

## 许可证

数据部分采用 **CC BY-NC 4.0**（见 [LICENSE](LICENSE)）；`scripts/` 代码采用 MIT（见 [scripts/LICENSE](scripts/LICENSE)）。

## 引用格式

如使用本数据集，请引用：

```bibtex
@dataset{harmcontext2026,
  title     = {HarmContext: A Multimodal Dataset for Covert Erotic-Service Risk Detection on Life-Service UGC Platforms},
  author    = {Chen, Chen},
  year      = {2026},
  version   = {v1.1},
  publisher = {GitHub},
  url       = {https://github.com/M0o0817/HarmContext},
  note      = {Data collected through 2026-04-29}
}
```

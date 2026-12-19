# itch.io 封面与画廊素材

本目录的封面和工作流画廊图均为项目原创、程序绘制的品牌插图（Pillow 矢量形状与文字，不含生成式 AI 图像内容），已上传至对应 itch.io 商品页：

| 文件 | 尺寸 | 使用项目 |
|---|---|---|
| `cover-sheetflow.png` | 1260 × 1000 | SheetFlow Local（id 5633645） |
| `cover-sheetprompt.png` | 1260 × 1000 | SheetPrompt Local（id 5668739） |
| `gallery-sheetflow-workflows.png` | 1280 × 720 | SheetFlow Local 画廊（itch 截图 ID 34264416）：合并 / 拆分 / 对账（Pro）三步流程示意 |
| `gallery-sheetprompt-workflow.png` | 1280 × 720 | SheetPrompt Local 画廊（itch 截图 ID 34264583）：模板 → 预览 → 运行流程示意 |

重新生成（Windows，Python 3.10+，安装 `Pillow` 与 `numpy`）：

```powershell
python scripts/make-cover-images.py
python scripts/make-gallery-images.py
```

封面与画廊图文案只描述已交付能力（SheetFlow：CSV/XLSX、合并/拆分、对账、Lite 免费与 Pro 解锁；SheetPrompt：OpenAI 兼容端点、模板、结果/错误列、重试/续跑、Lite/Pro 边界），不写具体价格，名额与价格以 itch.io 商品页和 README 为准。画廊图在页脚明确标注 **“Illustrative workflow diagram — not an in-app screenshot.”**，属于流程示意而非软件界面截图，不冒充真实截图。

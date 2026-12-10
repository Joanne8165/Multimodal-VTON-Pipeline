# Multimodal VTON Pipeline

面向真人照片的布料检索与虚拟试穿原型。用户提供衣服局部和风格描述，从本地样本库挑选布料，再用选中的图片引导衣服区域的重绘。

## 一次试穿如何进行

1. **确定服装区域。** 用与原图同尺寸的黑白遮罩标出衣服。可用 DeepLabV3 生成人体粗遮罩，再手工修正无袖边界、手臂和手机。
2. **检索候选。** CLIP ViT-B/32 分别编码服装局部和文本。脚本归一化两种特征，按图像 0.6、文本 0.4 融合后，对布料图库计算余弦相似度并取前十。示例含面向豹纹、玫瑰风格的文件名加分规则。
3. **人工选料。** Jupyter 面板预览候选。选定的文件名传给生成工作流。
4. **局部重绘。** ComfyUI 运行 SD 1.5，IP-Adapter 接收参考布料图，人物图和遮罩控制重绘区域。提交后可在 ComfyUI 中查看任务状态和输出。

开发实验使用 RTX 3060（6 GB）和 36 张本地样张。在一次豹纹玫瑰查询中，最终选用的 09 号样张排第十。实验能完成局部重绘，复杂参考花纹的迁移仍可能偏弱，参考模特图也可能影响目标人物的体型。

## 运行

在仓库根目录使用 Python 3.10。依赖文件记录了开发时使用的 PyTorch 2.1 / CUDA 11.8 组合。请准备有使用权的人物和布料图片，模型初次使用时需下载权重。

```bash
python -m pip install -r requirements.txt
```

按照 [人物与遮罩](inputs/README.md) 和 [布料样本库](fabric_db/README.md) 的说明放置素材。如需生成粗遮罩，先运行下面的命令，再检查并修正 `inputs/mask.png`。该命令会写入同名文件。

```bash
python src/mask_engineering/maskmaker.py
```

运行检索并打开选料界面。示例查询为带玫瑰装饰、对比强烈的豹纹丝绸，可在检索脚本入口更换文本。只做检索和选料时可以独立运行这两步。

```bash
python src/retrieval/fabric_search_ab_final.py
jupyter notebook notebooks/human_decision_ui.ipynb
```

## 生成后端

准备独立的 ComfyUI 服务，默认地址为 `http://127.0.0.1:8188`。开发记录使用 ComfyUI v0.7.0 和低显存模式。加载 [API 工作流](workflows/workflow_vton_template.json) 前，请安装支持 `IPAdapterAdvanced` 和 `IPAdapterModelLoader` 的 IP-Adapter Plus 扩展，并按实际模型文件名配置下列资源。

| ComfyUI 模型目录 | 模板引用 |
| --- | --- |
| `models/checkpoints/` | `v1-5-pruned-emaonly.safetensors` |
| `models/clip_vision/` | `pytorch_model.bin`（与 SD 1.5 IP-Adapter Plus 配套的 CLIP Vision 权重） |
| `models/ipadapter/` | `ip-adapter-plus_sd15.bin` |

将 `person.jpg`、`mask.png` 以及选中的布料图片放入 **ComfyUI 服务自己的 `input/` 目录**。在 Notebook 里执行最后一个单元，记录返回的任务 ID。生成完成后，结果在 ComfyUI 的 `output/` 目录中，文件名前缀为 `VTON_Result`。

也可以直接提交模板做单次验证。该入口使用 `qipao.jpg` 作为参考图，请先将它放入同一个 `input/` 目录。

```bash
python src/controller/vton_pipeline.py
```

## 源码入口

| 文件 | 职责 |
| --- | --- |
| [maskmaker.py](src/mask_engineering/maskmaker.py) | 生成供人工修正的人体粗遮罩 |
| [fabric_search_ab_final.py](src/retrieval/fabric_search_ab_final.py) | 图文特征融合、排序和候选导出 |
| [human_decision_ui.ipynb](notebooks/human_decision_ui.ipynb) | 候选预览、人工选择和任务提交 |
| [vton_pipeline.py](src/controller/vton_pipeline.py) | 读取并修改工作流，向生成后端提交请求 |

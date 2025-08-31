# Ground Estimation Toolkit Examples

这个目录包含了Ground Estimation Toolkit的使用示例。

## 目录结构

```
examples/
├── README.md                    # 本文件
├── data/                        # 示例数据
│   ├── 2025-05-21_13_24_41.jpg # 示例图像
│   └── test.json               # COCO标注文件
├── depth_pro.pt                # 深度估计模型 (需要手动获取)
├── sam_vit_h_4b8939.pth        # SAM分割模型 (需要下载)
├── basic_usage.py              # 基础使用示例
├── batch_processing.py         # 批量处理示例
└── input_output_demo.py        # 输入输出演示

# 运行后生成的输出目录
├── example_output/             # 默认输出
├── custom_output/              # 自定义输出
├── batch_output/               # 批量处理输出
└── demo_results/               # 演示输出
```

## 运行前准备

### 1. 安装依赖
```bash
cd ..  # 回到 ground_estimation_toolkit 根目录
pip install -e .
# 或者
pip install -r requirements.txt
```

### 2. 获取模型文件

**必需模型：**
- `depth_pro.pt`: 联系David通过Slack获取
- `sam_vit_h_4b8939.pth`: 自动下载或手动下载

**自动下载SAM模型：**
```bash
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth
```

### 3. 验证文件
运行前请确保以下文件存在：
- ✅ `data/2025-05-21_13_24_41.jpg` (已包含)
- ✅ `data/test.json` (已包含)  
- ❌ `depth_pro.pt` (需要获取)
- ❌ `sam_vit_h_4b8939.pth` (需要下载)

## 运行示例

### 基础使用
```bash
python basic_usage.py
```

### 批量处理
```bash
python batch_processing.py
```

### 输入输出演示
```bash
python input_output_demo.py
```

## 示例说明

### 1. basic_usage.py
演示了4种使用方式：
- 默认配置
- 自定义配置字典
- 配置文件
- 运行时参数覆盖

### 2. batch_processing.py  
演示批量处理多个图像：
- 自动查找所有图像文件
- 并行处理
- 统计和错误报告
- 性能分析

### 3. input_output_demo.py
详细演示输入输出：
- 输入文件要求
- 输出目录结构
- 不同配置方式的效果
- 结果文件说明

## 自定义示例

复制现有示例并修改：

1. **修改输入文件**：
   ```python
   image_path = "./data/your_image.jpg"
   annotation_path = "./data/your_annotations.json"
   ```

2. **修改输出路径**：
   ```python
   result = pipeline.process(
       image_path=image_path,
       output_dir="./my_custom_output"
   )
   ```

3. **调整参数**：
   ```python
   config = {
       "processing": {
           "threshold_distance": 2.0,  # 调整距离阈值
           "threshold_angle": 6        # 调整角度阈值
       }
   }
   ```

## 故障排除

### 常见错误

1. **模型文件不存在**
   ```
   FileNotFoundError: [Errno 2] No such file or directory: 'depth_pro.pt'
   ```
   **解决**: 获取并放置模型文件到examples目录

2. **CUDA内存不足**
   ```
   RuntimeError: CUDA out of memory
   ```
   **解决**: 使用CPU或减小图像尺寸

3. **导入错误**
   ```
   ModuleNotFoundError: No module named 'ground_estimation'
   ```
   **解决**: 确保正确安装包或设置PYTHONPATH

### 调试模式
启用详细日志：
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 添加新示例

1. 创建新的Python文件
2. 按照现有模式设置路径
3. 导入包：`from ground_estimation import GroundEstimationPipeline`
4. 添加到README中

有问题请查看主README.md或联系开发者。
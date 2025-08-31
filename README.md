# Danger Area Detection Toolkit

A comprehensive Python package for ground plane detection and safety area analysis from RGB images. This toolkit is designed for construction site safety monitoring, specifically detecting A-type safety barriers (A-Barricades) and analyzing enclosed safe areas around mobile cranes.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🚧 Construction Site Safety Monitoring

## Features

- **Depth Estimation**: Generate depth maps from single RGB images using DepthPro model
- **Object Detection**: Detect safety barriers and mobile cranes using COCO annotations or YOLO models  
- **Ground Plane Detection**: Robust ground plane detection using RANSAC algorithm
- **3D Position Calculation**: Calculate real-world 3D positions of detected objects
- **Safety Area Analysis**: Analyze and visualize enclosed safety areas
- **Configurable Pipeline**: Highly configurable processing pipeline with YAML config support
- **Modular Design**: Use individual components or the complete pipeline

## Installation

### Option 1: Install from source
```bash
git clone <repository-url>
cd ground_estimation_toolkit
pip install -e .
```

### Option 2: Install required dependencies manually
```bash
pip install numpy opencv-python pillow open3d torch torchvision ultralytics pyyaml scipy scikit-learn matplotlib tqdm
```

### Prerequisites
Before using the toolkit, you need to download the required model files:

1. **DepthPro Model**: `depth_pro.pt` (Contact David on Slack)
2. **YOLO Segmentation**: `yolov8x-seg.pt` (automatically downloaded)
3. **SAM Model**: `sam_vit_h_4b8939.pth` (automatically downloaded)

Place these files in your working directory or specify their paths in the configuration.

## Quick Start

### Basic Usage

```python
from ground_estimation import GroundEstimationPipeline

# Create pipeline with default configuration
pipeline = GroundEstimationPipeline()

# Process an image
result = pipeline.process(
    image_path="path/to/your/image.jpg",
    annotation_path="path/to/annotations.json",  # Optional
    output_dir="./results"
)

if result.success:
    print("✅ Processing successful!")
    
    # Access results
    depth_data = result.data['depth']
    ground_data = result.data['ground']
    positions_data = result.data['positions']
    
    print(f"Ground plane: {ground_data['plane_model']}")
    print(f"Detected barriers: {len(positions_data['filtered_barricades'])}")
else:
    print(f"❌ Processing failed: {result.get_metadata('error')}")
```

### Using Custom Configuration

```python
# Method 1: Configuration dictionary
config = {
    "processing": {
        "threshold_distance": 1.5,
        "threshold_angle": 6
    },
    "paths": {
        "output_dir": "./custom_output"
    }
}

pipeline = GroundEstimationPipeline(config)

# Method 2: Configuration file
pipeline = GroundEstimationPipeline.from_config("config.yaml")

# Method 3: Runtime parameter override
result = pipeline.process(
    image_path="image.jpg",
    processing_threshold_distance=2.0,  # Override at runtime
    paths_output_dir="./runtime_output"
)
```

## Configuration

The toolkit uses YAML configuration files. Here's the default configuration structure:

```yaml
# Input/Output paths
paths:
  data_dir: "./data"
  output_dir: "./output"
  depth_output: "depth"
  detection_output: "detection"
  ground_output: "ground"
  distance_output: "distance"
  enclosed_output: "enclosed"

# Processing parameters
processing:
  threshold_distance: 1.0  # Distance threshold in meters
  threshold_angle: 4       # Angle threshold in degrees

# Model paths
models:
  depth_pro_model: "depth_pro.pt"
  yolo_model: "yolov8x-seg.pt"
  sam_model: "sam_vit_h_4b8939.pth"

# Object detection settings
detection:
  target_objects:
    - "A_Barricade_Red"
    - "mobile-crane"
  confidence_threshold: 0.5

# Ground plane detection
ground_detection:
  ransac_threshold: 0.02
  max_iterations: 1000
  min_inliers: 1000
```

## Input Requirements

### Image Requirements
- **Format**: JPG, PNG, BMP, TIFF
- **Resolution**: Any resolution (automatically handled)
- **Content**: RGB images of construction sites with visible ground plane

### Annotation Requirements (Optional)
- **Format**: COCO JSON format
- **Required Objects**: 
  - `A_Barricade_Red`: Red safety barriers
  - `mobile-crane`: Mobile cranes
- **Bounding Boxes**: Must include x, y, width, height coordinates

### Directory Structure
```
project/
├── data/
│   ├── images/
│   │   └── your_image.jpg
│   └── annotations/
│       └── annotations.json
├── models/
│   ├── depth_pro.pt
│   ├── yolov8x-seg.pt
│   └── sam_vit_h_4b8939.pth
└── output/          # Created automatically
    ├── depth/
    ├── ground/
    ├── enclosed/
    └── ...
```

## Output

The toolkit generates several output files:

- **Depth Maps**: `output/depth/{filename}.png` and `.npy`
- **Point Clouds**: `output/ground/{filename}.ply`
- **Safety Areas**: `output/enclosed/{filename}_enclosed.png` and `.ply`
- **Distance Analysis**: `output/distance/{filename}.csv` and `.png`

## Advanced Usage

### Using Individual Components

```python
from ground_estimation.modules import DepthEstimator, GroundDetector
from ground_estimation.config import Config

# Use individual processors
config = Config()
depth_estimator = DepthEstimator(config.get('models'))
ground_detector = GroundDetector(config.get('ground_detection'))

# Process step by step
depth_result = depth_estimator.process(image_path)
ground_result = ground_detector.process(depth_result.pointcloud)
```

### Batch Processing

```python
import glob
from pathlib import Path

pipeline = GroundEstimationPipeline()

# Process multiple images
image_paths = glob.glob("data/images/*.jpg")

for image_path in image_paths:
    result = pipeline.process(
        image_path=image_path,
        output_dir=f"./batch_results/{Path(image_path).stem}"
    )
    
    if result.success:
        print(f"✅ Processed: {image_path}")
    else:
        print(f"❌ Failed: {image_path}")
```

## API Reference

### GroundEstimationPipeline

Main pipeline class for end-to-end processing.

#### Methods

- `__init__(config=None)`: Initialize pipeline
- `process(image_path, annotation_path=None, output_dir=None, **kwargs)`: Process image
- `from_config(config_path)`: Create from config file
- `get_config()`: Get current configuration
- `update_config(updates)`: Update configuration

#### Parameters

- `image_path` (str): Path to input RGB image
- `annotation_path` (str, optional): Path to COCO annotation file
- `output_dir` (str, optional): Output directory override
- `**kwargs`: Runtime parameter overrides using dot notation

### ProcessingResult

Container for processing results.

#### Attributes

- `data`: Main result data dictionary
- `metadata`: Additional metadata
- `success`: Boolean indicating success/failure

#### Methods

- `get_metadata(key, default=None)`: Get metadata value
- `set_metadata(key, value)`: Set metadata value

## Examples

See the `examples/` directory for complete usage examples:

- `basic_usage.py`: Basic pipeline usage
- `custom_config.py`: Custom configuration examples
- `batch_processing.py`: Batch processing example

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed and models are downloaded
2. **CUDA Issues**: Install appropriate PyTorch version for your CUDA setup
3. **Model Not Found**: Check model file paths in configuration
4. **Memory Issues**: Reduce image resolution or process images sequentially

### Logging

Enable debug logging for detailed information:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

pipeline = GroundEstimationPipeline()
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Citation

If you use this toolkit in your research, please cite:

```bibtex
@software{ground_estimation_toolkit,
  title={Ground Estimation Toolkit},
  author={David},
  year={2025},
  description={A Python package for ground plane detection and safety area analysis}
}
```

## Support

For support and questions:
- Contact David on Slack
- Create an issue on GitHub
- Check the examples directory for usage patterns
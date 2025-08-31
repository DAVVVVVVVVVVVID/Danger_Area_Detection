#!/usr/bin/env python3
"""
输入输出演示示例
"""

import sys
import os
from pathlib import Path

# Add the ground_estimation package to the path
current_dir = Path(__file__).parent
package_dir = current_dir.parent
sys.path.insert(0, str(package_dir))

from ground_estimation import GroundEstimationPipeline


def main():
    print("=== Ground Estimation Toolkit 输入输出演示 ===\n")
    
    # 1. 检查输入文件
    print("1. 输入文件要求:")
    print("   - 图像文件: JPG, PNG, BMP, TIFF格式")
    print("   - 标注文件: COCO JSON格式 (可选)")
    print("   - 必须包含的物体类别: A_Barricade_Red, mobile-crane\n")
    
    # 示例输入文件路径
    image_path = "./data/2025-05-21_13_24_41.jpg"
    annotation_path = "./data/test.json"
    
    print("2. 示例输入文件:")
    print(f"   图像文件: {image_path}")
    print(f"   图像文件存在: {'✅' if os.path.exists(image_path) else '❌'}")
    print(f"   标注文件: {annotation_path}")
    print(f"   标注文件存在: {'✅' if os.path.exists(annotation_path) else '❌'}\n")
    
    if not os.path.exists(image_path):
        print("❌ 请确保图像文件存在才能继续演示")
        return
    
    # 3. 输出配置演示
    print("3. 输出配置选项:")
    
    # 选项1: 默认输出
    print("\n   选项1: 使用默认输出路径")
    pipeline1 = GroundEstimationPipeline()
    result1 = pipeline1.process(
        image_path=image_path,
        annotation_path=annotation_path if os.path.exists(annotation_path) else None
    )
    
    if result1.success:
        print("   ✅ 处理成功!")
        print("   默认输出结构:")
        print("   ./output/")
        print("   ├── depth/2025-05-21_13_24_41.png")
        print("   ├── depth/2025-05-21_13_24_41.npy") 
        print("   ├── ground/2025-05-21_13_24_41.ply")
        print("   └── enclosed/2025-05-21_13_24_41_enclosed.png")
        print("   └── enclosed/2025-05-21_13_24_41_enclosed.ply")
    
    # 选项2: 自定义输出目录
    print("\n   选项2: 自定义输出目录")
    custom_output = "./demo_results/custom_experiment"
    result2 = pipeline1.process(
        image_path=image_path,
        annotation_path=annotation_path if os.path.exists(annotation_path) else None,
        output_dir=custom_output
    )
    
    if result2.success:
        print("   ✅ 处理成功!")
        print(f"   输出保存到: {custom_output}")
        
        # 列出实际创建的文件
        if os.path.exists(custom_output):
            print("   创建的文件:")
            for root, dirs, files in os.walk(custom_output):
                level = root.replace(custom_output, '').count(os.sep)
                indent = ' ' * 4 * (level + 1)
                print(f"{indent}{os.path.basename(root)}/")
                subindent = ' ' * 4 * (level + 2)
                for file in files:
                    print(f"{subindent}{file}")
    
    # 选项3: 配置文件方式
    print("\n   选项3: 通过配置指定输出")
    config = {
        "paths": {
            "output_dir": "./demo_results/config_experiment",
            "depth_output": "my_depth_results",
            "enclosed_output": "safety_zones"
        }
    }
    
    pipeline3 = GroundEstimationPipeline(config)
    result3 = pipeline3.process(
        image_path=image_path,
        annotation_path=annotation_path if os.path.exists(annotation_path) else None
    )
    
    if result3.success:
        print("   ✅ 处理成功!")
        print("   自定义目录结构:")
        print("   ./demo_results/config_experiment/")
        print("   ├── my_depth_results/")
        print("   └── safety_zones/")
    
    # 4. 输出内容说明
    print("\n4. 输出文件内容说明:")
    print("   📁 depth/           - 深度估计结果")
    print("      ├── .png         - 深度图可视化")
    print("      └── .npy         - 深度数据(numpy数组)")
    print("   📁 ground/          - 地面检测结果")
    print("      └── .ply         - 地面点云文件")
    print("   📁 enclosed/        - 安全区域分析")
    print("      ├── _enclosed.png - 安全区域标记图像")
    print("      └── _enclosed.ply - 安全区域点云")
    print("   📁 distance/        - 距离分析(可选)")
    print("      ├── .csv         - 距离数据")
    print("      └── .png         - 距离可视化")
    
    # 5. 编程方式访问结果
    if result1.success:
        print("\n5. 编程方式访问结果:")
        final_results = result1.data['final']
        print(f"   安全区域图像路径: {final_results['enclosed_image_path']}")
        print(f"   安全区域点云路径: {final_results['enclosed_pointcloud_path']}")
        
        positions = result1.data['positions']
        print(f"   检测到的围栏数量: {len(positions['barricade_positions'])}")
        print(f"   过滤后的围栏数量: {len(positions['filtered_barricades'])}")
        print(f"   检测到的起重机数量: {len(positions['crane_positions'])}")
    
    print(f"\n=== 演示完成 ===")
    print("💡 提示:")
    print("   - 修改 image_path 变量来处理其他图像")
    print("   - 调整配置参数来改变处理行为")
    print("   - 查看生成的文件了解详细结果")


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Basic usage example for Ground Estimation Toolkit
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
    """Main example function"""
    
    # Example 1: Using default configuration
    print("=== Example 1: Using default configuration ===")
    
    # Create pipeline with default settings
    pipeline = GroundEstimationPipeline()
    
    # Process an image
    image_path = "./data/2025-05-21_13_24_41.jpg"
    annotation_path = "./data/test.json"
    
    if os.path.exists(image_path):
        result = pipeline.process(
            image_path=image_path,
            annotation_path=annotation_path,
            output_dir="./example_output"
        )
        
        if result.success:
            print("✅ Processing successful!")
            print(f"Results saved to: ./example_output")
            
            # Access specific results
            depth_data = result.data['depth']
            print(f"Camera matrix: {depth_data['camera_matrix']}")
            
            ground_data = result.data['ground'] 
            print(f"Ground plane equation: {ground_data['plane_model']}")
            
            positions_data = result.data['positions']
            print(f"Filtered barricades: {len(positions_data['filtered_barricades'])}")
        else:
            print("❌ Processing failed!")
            print(f"Error: {result.get_metadata('error')}")
    else:
        print(f"❌ Image file not found: {image_path}")
    
    print("\n" + "="*60 + "\n")
    
    # Example 2: Using custom configuration
    print("=== Example 2: Using custom configuration ===")
    
    # Create custom config
    custom_config = {
        "processing": {
            "threshold_distance": 1.5,  # Increased distance threshold
            "threshold_angle": 6        # Increased angle threshold
        },
        "paths": {
            "output_dir": "./custom_output"
        }
    }
    
    pipeline_custom = GroundEstimationPipeline(custom_config)
    
    if os.path.exists(image_path):
        result_custom = pipeline_custom.process(
            image_path=image_path,
            annotation_path=annotation_path
        )
        
        if result_custom.success:
            print("✅ Custom processing successful!")
            positions_data = result_custom.data['positions']
            print(f"Filtered barricades (custom thresholds): {len(positions_data['filtered_barricades'])}")
        else:
            print("❌ Custom processing failed!")
    
    print("\n" + "="*60 + "\n")
    
    # Example 3: Using configuration file
    print("=== Example 3: Using configuration file ===")
    
    # Create a custom config file
    config_file_path = "./custom_config.yaml"
    config_content = """
# Custom configuration for ground estimation
paths:
  output_dir: "./file_config_output"
  
processing:
  threshold_distance: 2.0
  threshold_angle: 8

visualization:
  save_intermediate_results: true
"""
    
    with open(config_file_path, 'w') as f:
        f.write(config_content)
    
    # Use config file
    pipeline_file = GroundEstimationPipeline.from_config(config_file_path)
    
    if os.path.exists(image_path):
        result_file = pipeline_file.process(
            image_path=image_path,
            annotation_path=annotation_path
        )
        
        if result_file.success:
            print("✅ File config processing successful!")
            print(f"Config file used: {config_file_path}")
        else:
            print("❌ File config processing failed!")
    
    # Clean up
    if os.path.exists(config_file_path):
        os.remove(config_file_path)
    
    print("\n" + "="*60 + "\n")
    
    # Example 4: Runtime parameter override
    print("=== Example 4: Runtime parameter override ===")
    
    pipeline_override = GroundEstimationPipeline()
    
    if os.path.exists(image_path):
        result_override = pipeline_override.process(
            image_path=image_path,
            annotation_path=annotation_path,
            output_dir="./override_output",
            # Override specific parameters at runtime
            processing_threshold_distance=0.8,
            processing_threshold_angle=3
        )
        
        if result_override.success:
            print("✅ Runtime override processing successful!")
            positions_data = result_override.data['positions']
            print(f"Filtered barricades (runtime override): {len(positions_data['filtered_barricades'])}")
        else:
            print("❌ Runtime override processing failed!")


if __name__ == "__main__":
    main()
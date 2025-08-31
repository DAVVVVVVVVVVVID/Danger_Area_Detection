#!/usr/bin/env python3
"""
Batch processing example for Ground Estimation Toolkit
"""

import sys
import os
import glob
from pathlib import Path
import time

# Add the ground_estimation package to the path
current_dir = Path(__file__).parent
package_dir = current_dir.parent
sys.path.insert(0, str(package_dir))

from ground_estimation import GroundEstimationPipeline


def main():
    """Batch processing example"""
    
    # Setup paths
    input_dir = "./data"
    output_base_dir = "./batch_output"
    annotation_file = "./data/test.json"
    
    # Create pipeline
    config = {
        "processing": {
            "threshold_distance": 1.0,
            "threshold_angle": 4
        },
        "visualization": {
            "save_intermediate_results": True
        }
    }
    
    pipeline = GroundEstimationPipeline(config)
    
    # Find all images
    image_patterns = ["*.jpg", "*.jpeg", "*.png"]
    image_paths = []
    
    for pattern in image_patterns:
        image_paths.extend(glob.glob(os.path.join(input_dir, pattern)))
    
    if not image_paths:
        print(f"❌ No images found in {input_dir}")
        return
    
    print(f"Found {len(image_paths)} images to process")
    
    # Process each image
    results = []
    start_time = time.time()
    
    for i, image_path in enumerate(image_paths):
        filename = Path(image_path).stem
        output_dir = os.path.join(output_base_dir, filename)
        
        print(f"\n[{i+1}/{len(image_paths)}] Processing: {filename}")
        
        try:
            # Process the image
            result = pipeline.process(
                image_path=image_path,
                annotation_path=annotation_file if os.path.exists(annotation_file) else None,
                output_dir=output_dir
            )
            
            if result.success:
                print(f"✅ Success: {filename}")
                
                # Extract some statistics
                depth_data = result.data['depth']
                ground_data = result.data['ground']
                positions_data = result.data['positions']
                
                stats = {
                    'filename': filename,
                    'success': True,
                    'image_size': f"{depth_data['width']}x{depth_data['height']}",
                    'focal_length': depth_data['focal_length'],
                    'ground_plane': str(ground_data['plane_model']),
                    'total_barricades': len(positions_data['barricade_positions']),
                    'filtered_barricades': len(positions_data['filtered_barricades']),
                    'total_cranes': len(positions_data['crane_positions']),
                    'output_dir': output_dir
                }
                
                results.append(stats)
                
                print(f"   - Image size: {stats['image_size']}")
                print(f"   - Barricades: {stats['total_barricades']} → {stats['filtered_barricades']} filtered")
                print(f"   - Cranes: {stats['total_cranes']}")
                
            else:
                print(f"❌ Failed: {filename}")
                error = result.get_metadata('error', 'Unknown error')
                print(f"   Error: {error}")
                
                results.append({
                    'filename': filename,
                    'success': False,
                    'error': error
                })
                
        except Exception as e:
            print(f"❌ Exception: {filename}")
            print(f"   Error: {str(e)}")
            
            results.append({
                'filename': filename,
                'success': False,
                'error': str(e)
            })
    
    # Summary
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"\n{'='*60}")
    print("BATCH PROCESSING SUMMARY")
    print(f"{'='*60}")
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    print(f"Total images: {len(image_paths)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")
    print(f"Success rate: {len(successful)/len(image_paths)*100:.1f}%")
    print(f"Total time: {total_time:.1f} seconds")
    print(f"Average time per image: {total_time/len(image_paths):.1f} seconds")
    
    if failed:
        print(f"\nFailed images:")
        for result in failed:
            print(f"  - {result['filename']}: {result.get('error', 'Unknown error')}")
    
    if successful:
        print(f"\nStatistics from successful processes:")
        total_barricades = sum(r['total_barricades'] for r in successful)
        total_filtered = sum(r['filtered_barricades'] for r in successful)
        total_cranes = sum(r['total_cranes'] for r in successful)
        
        print(f"  - Total barricades detected: {total_barricades}")
        print(f"  - Total barricades after filtering: {total_filtered}")
        print(f"  - Total cranes detected: {total_cranes}")
        print(f"  - Average filtering rate: {(1-total_filtered/max(total_barricades,1))*100:.1f}%")
    
    print(f"\nOutput saved to: {output_base_dir}")


if __name__ == "__main__":
    main()
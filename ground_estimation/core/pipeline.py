import os
import sys
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, Union, List
import logging

# Add the src directory to the path to import original modules
current_dir = Path(__file__).parent.parent.parent.parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

from ..config.config_loader import Config
from .processor import BaseProcessor, ProcessingResult

logger = logging.getLogger(__name__)


class GroundEstimationPipeline:
    """Main pipeline for ground estimation and safety area detection"""
    
    def __init__(self, config: Optional[Union[str, Dict, Config]] = None):
        """
        Initialize the pipeline
        
        Args:
            config: Configuration as file path, dict, or Config object
        """
        self.config = self._load_config(config)
        self._setup_logging()
        self._initialize_processors()
        self._models = {}
        
    def _load_config(self, config: Optional[Union[str, Dict, Config]]) -> Config:
        """Load and validate configuration"""
        if config is None:
            return Config()
        elif isinstance(config, str):
            return Config(config)
        elif isinstance(config, dict):
            return Config.from_dict(config)
        elif isinstance(config, Config):
            return config
        else:
            raise ValueError("Config must be a file path, dictionary, or Config object")
    
    def _setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def _initialize_processors(self):
        """Initialize all processing steps"""
        # Import processors after adding src to path
        try:
            from depth_pro_infer import load_depth_model, run_depth_estimation, save_depth_output
            from ground import detect_ground_plane_ransac, add_ground_projections
            from point_cloud import create_pointcloud_from_depth
            from coco import get_bboxes_and_labels_from_coco, get_object_positions_from_coco_and_pointcloud, filter_objects_by_label, compute_crane_3d_positions
            from filter import filter_a_barricades_near_crane, select_a_barricades_by_angle
            from abari import mark_enclosed_ground_area, mark_ground_on_image
            
            # Store references to original functions
            self._depth_funcs = {
                'load_model': load_depth_model,
                'run_estimation': run_depth_estimation,
                'save_output': save_depth_output
            }
            self._ground_funcs = {
                'detect_plane': detect_ground_plane_ransac,
                'add_projections': add_ground_projections
            }
            self._point_cloud_funcs = {
                'create_pointcloud': create_pointcloud_from_depth
            }
            self._coco_funcs = {
                'get_bboxes': get_bboxes_and_labels_from_coco,
                'get_positions': get_object_positions_from_coco_and_pointcloud,
                'filter_objects': filter_objects_by_label,
                'compute_crane_positions': compute_crane_3d_positions
            }
            self._filter_funcs = {
                'filter_near_crane': filter_a_barricades_near_crane,
                'select_by_angle': select_a_barricades_by_angle
            }
            self._abari_funcs = {
                'mark_enclosed_area': mark_enclosed_ground_area,
                'mark_ground_image': mark_ground_on_image
            }
            
            logger.info("Successfully initialized all processors")
            
        except ImportError as e:
            logger.error(f"Failed to import processing modules: {e}")
            raise
    
    def process(self, 
                image_path: str,
                annotation_path: Optional[str] = None,
                output_dir: Optional[str] = None,
                **kwargs) -> ProcessingResult:
        """
        Process a single image through the complete pipeline
        
        Args:
            image_path: Path to input RGB image
            annotation_path: Path to COCO annotation file
            output_dir: Output directory (overrides config)
            **kwargs: Additional parameters to override config
            
        Returns:
            ProcessingResult containing all pipeline outputs
        """
        try:
            # Update config with any provided overrides
            config_updates = kwargs.copy()
            if output_dir:
                config_updates['paths.output_dir'] = output_dir
            
            for key, value in config_updates.items():
                self.config.set(key, value)
            
            # Setup paths
            file_name = Path(image_path).stem
            self._setup_output_paths(file_name)
            
            logger.info(f"Starting pipeline processing for {image_path}")
            
            # Step 1: Depth estimation
            depth_result = self._run_depth_estimation(image_path, file_name)
            
            # Step 2: Object detection (from COCO annotations)
            if annotation_path is None:
                annotation_path = self.config.get('paths.data_dir', './data') + '/ABARI/test.json'
            
            detection_result = self._run_object_detection(annotation_path, image_path)
            
            # Step 3: Point cloud generation
            pointcloud_result = self._generate_pointcloud(
                depth_result['depth_np'],
                depth_result['image_rgb'],
                depth_result['camera_matrix']
            )
            
            # Step 4: Ground plane detection
            ground_result = self._detect_ground_plane(pointcloud_result['pointcloud'])
            
            # Step 5: 3D position calculation and filtering
            positions_result = self._calculate_and_filter_positions(
                detection_result['objects'],
                pointcloud_result['pointcloud'],
                depth_result['depth_np'],
                depth_result['camera_matrix'],
                depth_result['image_rgb'],
                ground_result['plane_model']
            )
            
            # Step 6: Mark enclosed areas
            final_result = self._mark_enclosed_areas(
                pointcloud_result['pointcloud'],
                ground_result['inliers'],
                positions_result['filtered_barricades'],
                depth_result['camera_matrix'],
                image_path,
                file_name
            )
            
            # Combine all results
            pipeline_result = ProcessingResult(
                data={
                    'depth': depth_result,
                    'detection': detection_result,
                    'pointcloud': pointcloud_result,
                    'ground': ground_result,
                    'positions': positions_result,
                    'final': final_result
                },
                metadata={
                    'image_path': image_path,
                    'file_name': file_name,
                    'config': self.config.to_dict()
                }
            )
            
            logger.info("Pipeline processing completed successfully")
            return pipeline_result
            
        except Exception as e:
            logger.error(f"Pipeline processing failed: {e}")
            return ProcessingResult(data=None, metadata={'error': str(e)})
    
    def _setup_output_paths(self, file_name: str):
        """Setup output directory paths"""
        base_output = self.config.get('paths.output_dir', './output')
        
        # Create output directories
        for subdir in ['depth', 'detection', 'ground', 'distance', 'enclosed']:
            dir_path = Path(base_output) / subdir
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def _run_depth_estimation(self, image_path: str, file_name: str) -> Dict[str, Any]:
        """Run depth estimation step"""
        logger.info("Running depth estimation...")
        
        # Load model if not already loaded
        if 'depth_model' not in self._models:
            self._models['depth_model'] = self._depth_funcs['load_model']()
        
        model, transform, device = self._models['depth_model']
        
        # Run depth estimation
        depth_np, image_rgb, focal_length = self._depth_funcs['run_estimation'](
            model, transform, image_path, device
        )
        
        # Create camera matrix
        height, width = depth_np.shape
        f = int(focal_length)
        K = np.array([[f, 0, width / 2],
                      [0, f, height / 2],
                      [0, 0, 1]])
        
        # Save depth output
        depth_output_dir = self.config.get('paths.output_dir', './output') + '/' + self.config.get('paths.depth_output', 'depth')
        self._depth_funcs['save_output'](depth_np, file_name, depth_output_dir)
        
        logger.info(f"Depth estimation completed. Camera matrix shape: {K.shape}")
        
        return {
            'depth_np': depth_np,
            'image_rgb': image_rgb,
            'focal_length': focal_length,
            'camera_matrix': K,
            'height': height,
            'width': width
        }
    
    def _run_object_detection(self, annotation_path: str, image_path: str) -> Dict[str, Any]:
        """Run object detection step"""
        logger.info("Running object detection...")
        
        # Get COCO annotations
        objects = self._coco_funcs['get_bboxes'](annotation_path, os.path.basename(image_path))
        
        # Filter by target objects
        target_objects = self.config.get('detection.target_objects', ["A_Barricade_Red", "mobile-crane"])
        filtered_objects = {}
        
        for obj_type in target_objects:
            filtered_objects[obj_type] = self._coco_funcs['filter_objects'](objects, obj_type)
        
        logger.info(f"Object detection completed. Found objects: {[(k, len(v)) for k, v in filtered_objects.items()]}")
        
        return {
            'objects': filtered_objects,
            'all_objects': objects
        }
    
    def _generate_pointcloud(self, depth_np: np.ndarray, image_rgb: np.ndarray, camera_matrix: np.ndarray) -> Dict[str, Any]:
        """Generate point cloud from depth and RGB"""
        logger.info("Generating point cloud...")
        
        pointcloud = self._point_cloud_funcs['create_pointcloud'](depth_np, image_rgb, camera_matrix)
        
        logger.info("Point cloud generation completed")
        
        return {
            'pointcloud': pointcloud
        }
    
    def _detect_ground_plane(self, pointcloud) -> Dict[str, Any]:
        """Detect ground plane using RANSAC"""
        logger.info("Detecting ground plane...")
        
        plane_model, inliers = self._ground_funcs['detect_plane'](pointcloud)
        
        logger.info(f"Ground plane detection completed. Plane equation: {plane_model}")
        
        return {
            'plane_model': plane_model,
            'inliers': inliers
        }
    
    def _calculate_and_filter_positions(self, objects: Dict[str, List], pointcloud, depth_np: np.ndarray, 
                                      camera_matrix: np.ndarray, image_rgb: np.ndarray, plane_model) -> Dict[str, Any]:
        """Calculate 3D positions and apply filtering"""
        logger.info("Calculating 3D positions and filtering...")
        
        # Get positions for barricades and cranes
        barricade_positions = self._coco_funcs['get_positions'](
            objects.get('A_Barricade_Red', []), pointcloud, camera_matrix, depth_np
        )
        
        crane_positions = self._coco_funcs['compute_crane_positions'](
            image_rgb, depth_np, objects.get('mobile-crane', []), camera_matrix
        )
        
        # Add ground projections
        barricade_positions = self._ground_funcs['add_projections'](barricade_positions, plane_model)
        crane_positions = self._ground_funcs['add_projections'](crane_positions, plane_model)
        
        # Apply filtering
        threshold_distance = self.config.get('processing.threshold_distance', 1.0)
        threshold_angle = self.config.get('processing.threshold_angle', 4)
        
        filtered_barricades = []
        
        for crane in crane_positions:
            # Filter by distance
            near_barricades = self._filter_funcs['filter_near_crane'](
                crane, barricade_positions, threshold_distance=threshold_distance
            )
            
            # Filter by angle
            angle_filtered = self._filter_funcs['select_by_angle'](
                crane, near_barricades, angle_bin_size_deg=threshold_angle
            )
            
            filtered_barricades.extend(angle_filtered)
        
        logger.info(f"Position calculation completed. Filtered barricades: {len(filtered_barricades)}")
        
        return {
            'barricade_positions': barricade_positions,
            'crane_positions': crane_positions,
            'filtered_barricades': filtered_barricades
        }
    
    def _mark_enclosed_areas(self, pointcloud, inliers, filtered_barricades: List, 
                           camera_matrix: np.ndarray, image_path: str, file_name: str) -> Dict[str, Any]:
        """Mark enclosed safety areas"""
        logger.info("Marking enclosed areas...")
        
        # Setup output paths
        base_output = self.config.get('paths.output_dir', './output')
        enclosed_dir = self.config.get('paths.enclosed_output', 'enclosed')
        
        enclosed_image_path = f"{base_output}/{enclosed_dir}/{file_name}_enclosed.png"
        enclosed_pointcloud_path = f"{base_output}/{enclosed_dir}/{file_name}_enclosed.ply"
        
        # Mark ground on image
        self._abari_funcs['mark_ground_image'](
            pointcloud, inliers, filtered_barricades, camera_matrix, image_path, enclosed_image_path
        )
        
        # Mark enclosed ground area
        self._abari_funcs['mark_enclosed_area'](
            pointcloud, inliers, filtered_barricades, enclosed_pointcloud_path
        )
        
        logger.info("Enclosed area marking completed")
        
        return {
            'enclosed_image_path': enclosed_image_path,
            'enclosed_pointcloud_path': enclosed_pointcloud_path
        }
    
    @classmethod
    def from_config(cls, config_path: str) -> 'GroundEstimationPipeline':
        """
        Create pipeline from configuration file
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Configured pipeline instance
        """
        return cls(config_path)
    
    def get_config(self) -> Config:
        """Get current configuration"""
        return self.config
    
    def update_config(self, updates: Dict[str, Any]):
        """Update configuration parameters"""
        self.config.update(updates)
import os
from pathlib import Path
from typing import List, Optional


SUPPORTED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}


def validate_image_path(image_path: str) -> bool:
    """
    Validate image file path
    
    Args:
        image_path: Path to image file
        
    Returns:
        True if valid, False otherwise
    """
    if not os.path.exists(image_path):
        return False
    
    extension = Path(image_path).suffix.lower()
    return extension in SUPPORTED_IMAGE_EXTENSIONS


def validate_config(config_dict: dict, required_keys: Optional[List[str]] = None) -> bool:
    """
    Validate configuration dictionary
    
    Args:
        config_dict: Configuration dictionary to validate
        required_keys: List of required keys (dot notation supported)
        
    Returns:
        True if valid, False otherwise
    """
    if not isinstance(config_dict, dict):
        return False
    
    if required_keys:
        for key in required_keys:
            if not _has_nested_key(config_dict, key):
                return False
    
    return True


def _has_nested_key(data: dict, key: str) -> bool:
    """
    Check if nested key exists in dictionary
    
    Args:
        data: Dictionary to check
        key: Key in dot notation (e.g., 'paths.output_dir')
        
    Returns:
        True if key exists, False otherwise
    """
    keys = key.split('.')
    current = data
    
    try:
        for k in keys:
            current = current[k]
        return True
    except (KeyError, TypeError):
        return False


def validate_output_directory(output_dir: str, create_if_missing: bool = True) -> bool:
    """
    Validate output directory
    
    Args:
        output_dir: Output directory path
        create_if_missing: Whether to create directory if it doesn't exist
        
    Returns:
        True if valid/created, False otherwise
    """
    try:
        if not os.path.exists(output_dir):
            if create_if_missing:
                os.makedirs(output_dir, exist_ok=True)
                return True
            else:
                return False
        
        return os.path.isdir(output_dir) and os.access(output_dir, os.W_OK)
    
    except (OSError, PermissionError):
        return False
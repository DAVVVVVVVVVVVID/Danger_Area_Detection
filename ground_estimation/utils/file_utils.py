import os
from pathlib import Path
from typing import Optional


def ensure_directory(path: str) -> str:
    """
    Ensure directory exists, create if it doesn't
    
    Args:
        path: Directory path
        
    Returns:
        Absolute path to the directory
    """
    abs_path = os.path.abspath(path)
    os.makedirs(abs_path, exist_ok=True)
    return abs_path


def get_file_extension(filepath: str) -> str:
    """
    Get file extension from filepath
    
    Args:
        filepath: Path to file
        
    Returns:
        File extension including the dot (e.g., '.jpg')
    """
    return Path(filepath).suffix.lower()


def get_filename_without_extension(filepath: str) -> str:
    """
    Get filename without extension
    
    Args:
        filepath: Path to file
        
    Returns:
        Filename without extension
    """
    return Path(filepath).stem


def build_output_path(base_dir: str, subdir: str, filename: str, extension: str) -> str:
    """
    Build output file path
    
    Args:
        base_dir: Base output directory
        subdir: Subdirectory name
        filename: Filename without extension
        extension: File extension (with or without dot)
        
    Returns:
        Complete output file path
    """
    if not extension.startswith('.'):
        extension = '.' + extension
    
    output_dir = Path(base_dir) / subdir
    output_dir.mkdir(parents=True, exist_ok=True)
    
    return str(output_dir / (filename + extension))
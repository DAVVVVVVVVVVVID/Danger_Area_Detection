"""
Ground Estimation Toolkit

A Python package for ground plane detection and safety area analysis from RGB images.
"""

from .core.pipeline import GroundEstimationPipeline
from .core.processor import BaseProcessor
from .config.config_loader import Config

__version__ = "1.0.0"
__author__ = "David"

__all__ = [
    "GroundEstimationPipeline",
    "BaseProcessor", 
    "Config"
]
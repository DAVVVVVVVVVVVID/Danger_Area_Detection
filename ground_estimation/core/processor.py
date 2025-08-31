from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class BaseProcessor(ABC):
    """Base class for all processing steps in the pipeline"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize processor
        
        Args:
            config: Configuration dictionary for this processor
        """
        self.config = config or {}
        self._setup_logging()
    
    def _setup_logging(self):
        """Setup logging for the processor"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    @abstractmethod
    def process(self, *args, **kwargs) -> Any:
        """
        Process input data
        
        Args:
            *args: Variable positional arguments
            **kwargs: Variable keyword arguments
            
        Returns:
            Processed data
        """
        pass
    
    def validate_inputs(self, *args, **kwargs) -> bool:
        """
        Validate input data
        
        Args:
            *args: Variable positional arguments
            **kwargs: Variable keyword arguments
            
        Returns:
            True if inputs are valid, False otherwise
        """
        return True
    
    def log_progress(self, message: str, level: str = "info"):
        """
        Log processing progress
        
        Args:
            message: Message to log
            level: Log level (info, warning, error, debug)
        """
        log_func = getattr(logger, level.lower(), logger.info)
        log_func(f"[{self.__class__.__name__}] {message}")


class ProcessingResult:
    """Container for processing results"""
    
    def __init__(self, data: Any = None, metadata: Optional[Dict[str, Any]] = None):
        """
        Initialize processing result
        
        Args:
            data: Main result data
            metadata: Additional metadata about the result
        """
        self.data = data
        self.metadata = metadata or {}
        self.success = data is not None
    
    def get_metadata(self, key: str, default: Any = None) -> Any:
        """
        Get metadata value
        
        Args:
            key: Metadata key
            default: Default value if key not found
            
        Returns:
            Metadata value
        """
        return self.metadata.get(key, default)
    
    def set_metadata(self, key: str, value: Any):
        """
        Set metadata value
        
        Args:
            key: Metadata key
            value: Metadata value
        """
        self.metadata[key] = value
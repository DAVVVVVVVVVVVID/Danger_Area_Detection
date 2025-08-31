import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional


class Config:
    """Configuration loader and manager"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration
        
        Args:
            config_path: Path to custom config file. If None, uses default config.
        """
        self._config = {}
        
        # Load default config first
        default_config_path = Path(__file__).parent / "default_config.yaml"
        self._load_config_file(default_config_path)
        
        # Load custom config if provided
        if config_path and os.path.exists(config_path):
            self._load_config_file(config_path)
    
    def _load_config_file(self, config_path: Path):
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
                if config_data:
                    self._merge_configs(self._config, config_data)
        except Exception as e:
            raise ValueError(f"Error loading config from {config_path}: {e}")
    
    def _merge_configs(self, base: Dict, update: Dict):
        """Recursively merge configuration dictionaries"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_configs(base[key], value)
            else:
                base[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        
        Args:
            key: Configuration key (e.g., 'processing.threshold_distance')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any):
        """
        Set configuration value using dot notation
        
        Args:
            key: Configuration key (e.g., 'processing.threshold_distance')
            value: Value to set
        """
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def update(self, updates: Dict[str, Any]):
        """
        Update multiple configuration values
        
        Args:
            updates: Dictionary of key-value pairs to update
        """
        for key, value in updates.items():
            self.set(key, value)
    
    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as dictionary"""
        return self._config.copy()
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'Config':
        """
        Create Config instance from dictionary
        
        Args:
            config_dict: Configuration dictionary
            
        Returns:
            Config instance
        """
        config = cls()
        config._config = config_dict.copy()
        return config
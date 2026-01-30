"""
Configuration Manager for PyQt Foraging Control System

Handles application configuration, settings, and preferences.
"""

import logging
import json
import os
from typing import Dict, Any, Optional


class ConfigManager:
    """
    Manages application configuration and settings
    """
    
    def __init__(self, config_file: str = "config.json"):
        self.logger = logging.getLogger(__name__)
        self.config_file = config_file
        self.config = self._load_default_config()
        
        # Load existing config if available
        self.load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration"""
        return {
            "system": {
                "data_logging_enabled": True,
                "log_directory": "data/logs",
                "max_log_files": 10
            },
            "hardware": {
                "adwin_process_delay": 150000,
                "aod_voltage_range": [0.0, 10.0],
                "aod_modulation_range": [0.0, 5.0]
            },
            "rl": {
                "learning_rate": 1e-5,
                "discount_factor": 0.99,
                "batch_size": 25,
                "n_epochs": 5,
                "model_directory": "models"
            },
            "gui": {
                "window_geometry": [100, 100, 1200, 800],
                "theme": "light"
            }
        }
    
    def load_config(self) -> bool:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults
                    self._deep_update(self.config, loaded_config)
                    self.logger.info(f"Configuration loaded from {self.config_file}")
                    return True
            else:
                self.logger.info("No existing config file, using defaults")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to load config: {str(e)}")
            return False
    
    def save_config(self) -> bool:
        """Save configuration to file"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
                
            self.logger.info(f"Configuration saved to {self.config_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save config: {str(e)}")
            return False
    
    def _deep_update(self, target: Dict, source: Dict):
        """Deep update dictionary"""
        for key, value in source.items():
            if isinstance(value, dict) and key in target:
                self._deep_update(target[key], value)
            else:
                target[key] = value
    
    def get_config(self, section: str = None) -> Dict[str, Any]:
        """Get configuration section"""
        if section:
            return self.config.get(section, {})
        return self.config
    
    def set_config(self, section: str, key: str, value: Any) -> bool:
        """Set configuration value"""
        try:
            if section not in self.config:
                self.config[section] = {}
            self.config[section][key] = value
            return True
        except Exception as e:
            self.logger.error(f"Failed to set config: {str(e)}")
            return False
    
    def get_system_config(self) -> Dict[str, Any]:
        """Get system configuration"""
        return self.get_config("system")
    
    def get_hardware_config(self) -> Dict[str, Any]:
        """Get hardware configuration"""
        return self.get_config("hardware")
    
    def get_rl_config(self) -> Dict[str, Any]:
        """Get RL configuration"""
        return self.get_config("rl")
    
    def get_gui_config(self) -> Dict[str, Any]:
        """Get GUI configuration"""
        return self.get_config("gui")
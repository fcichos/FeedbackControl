#!/usr/bin/env python3
"""
Test script to verify FeedbackControl installation
"""

import sys
import logging
from PyQt5.QtWidgets import QApplication

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def test_imports():
    """Test that all modules can be imported"""
    logger.info("Testing FeedbackControl imports...")
    
    try:
        # Test core modules
        from src.main import ForagingControlApp
        logger.info("✅ Main application module imported successfully")
        
        # Test hardware modules
        from src.hardware.adwin_interface import ADwinInterface
        from src.hardware.aod_controller import AODController
        from src.hardware.camera_interface import CameraInterface
        logger.info("✅ Hardware modules imported successfully")
        
        # Test GUI modules
        from src.gui.main_window import MainWindow
        logger.info("✅ GUI modules imported successfully")
        
        # Test RL modules
        from src.rl.foraging_agent import ForagingAgent
        logger.info("✅ RL modules imported successfully")
        
        # Test data modules
        from src.data.data_logger import DataLogger
        from src.data.data_visualization import DataVisualization
        logger.info("✅ Data modules imported successfully")
        
        # Test utils
        from src.utils.config_manager import ConfigManager
        logger.info("✅ Utility modules imported successfully")
        
        return True
        
    except ImportError as e:
        logger.error(f"❌ Import failed: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected error: {str(e)}")
        return False

def test_basic_functionality():
    """Test basic functionality without GUI"""
    logger.info("Testing basic functionality...")
    
    try:
        # Test configuration manager
        from src.utils.config_manager import ConfigManager
        config = ConfigManager()
        config_data = config.get_config()
        assert isinstance(config_data, dict)
        logger.info("✅ Configuration manager working")
        
        # Test data logger
        from src.data.data_logger import DataLogger
        data_logger = DataLogger()
        assert data_logger.start_session()
        assert data_logger.end_session()
        logger.info("✅ Data logger working")
        
        # Test visualization
        from src.data.data_visualization import DataVisualization
        visualization = DataVisualization()
        assert visualization.get_visualization_status()['available'] == visualization.available
        logger.info("✅ Data visualization working")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Functionality test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    logger.info("Starting FeedbackControl installation test...")
    
    # Create Qt application for GUI tests
    app = QApplication(sys.argv)
    
    # Run tests
    import_success = test_imports()
    functionality_success = test_basic_functionality()
    
    # Summary
    logger.info("\n" + "="*50)
    logger.info("FEEDBACKCONTROL INSTALLATION TEST RESULTS")
    logger.info("="*50)
    
    if import_success and functionality_success:
        logger.info("🎉 ALL TESTS PASSED!")
        logger.info("✅ FeedbackControl is ready to use")
        logger.info("\nTo start the application, run:")
        logger.info("  python -m FeedbackControl")
        logger.info("  or")
        logger.info("  python src/main.py")
        return True
    else:
        logger.error("❌ Some tests failed")
        if not import_success:
            logger.error("  - Import test failed")
        if not functionality_success:
            logger.error("  - Functionality test failed")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
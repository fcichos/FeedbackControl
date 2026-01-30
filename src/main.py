#!/usr/bin/env python3
"""
Main application entry point for PyQt Foraging Control System

This application translates the LabView AOD control system to PyQt/Python
with integrated reinforcement learning for optical trapping.
"""

import sys
import logging
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QObject, pyqtSignal
from gui.main_window import MainWindow
from hardware.aod_controller import AODController
from hardware.adwin_interface import ADwinInterface
from hardware.camera_interface import CameraInterface
from rl.foraging_agent import ForagingAgent
from utils.config_manager import ConfigManager
from data.data_logger import DataLogger
from data.data_visualization import DataVisualization


class ForagingControlApp(QObject):
    """Main application controller that coordinates all components"""
    
    # Signals for inter-component communication
    update_status = pyqtSignal(str)
    particle_position_updated = pyqtSignal(object)
    aod_command_sent = pyqtSignal(object)
    rl_decision_made = pyqtSignal(object)
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.config = ConfigManager()
        self.data_logger = DataLogger()
        
        # Hardware components
        self.adwin = ADwinInterface()
        self.aod_controller = AODController(self.adwin)
        self.camera = CameraInterface()
        
        # RL components
        self.foraging_agent = ForagingAgent()
        
        # Connect signals
        self._connect_signals()
        
        # Connect RL signals
        self.foraging_agent.rl_status_changed.connect(self.update_status)
        self.foraging_agent.rl_decision_made.connect(self.rl_decision_made)
        self.foraging_agent.rl_reward_received.connect(self._on_rl_reward_received)
        self.foraging_agent.rl_episode_completed.connect(self._on_rl_episode_completed)
        self.foraging_agent.rl_error.connect(self.update_status)
        
    def _connect_signals(self):
        """Connect signals between components"""
        # Connect AOD controller status updates
        self.aod_controller.status_updated.connect(self.update_status)
        
        # Connect data logging
        self.particle_position_updated.connect(self.data_logger.log_position)
        self.aod_command_sent.connect(self.data_logger.log_aod_command)
        
        # Note: RL decision connection will be added when RL integration is complete
        # self.rl_decision_made.connect(self.data_logger.log_rl_decision)
        
    def start(self):
        """Start all components and systems"""
        self.logger.info("Starting Foraging Control System")
        
        # Initialize hardware
        if not self.adwin.initialize():
            self.logger.error("Failed to initialize ADwin interface")
            return False
            
        if not self.aod_controller.initialize():
            self.logger.error("Failed to initialize AOD controller")
            return False
            
        # Initialize camera (simulation mode on macOS)
        import platform
        simulation_mode = platform.system() != "Windows"
        if not self.camera.initialize(simulation=simulation_mode):
            self.logger.warning("Camera initialization failed, continuing without camera")
        
        # Initialize RL agent
        self.foraging_agent = ForagingAgent()
        self.foraging_agent.initialize()
        
        # Initialize data visualization
        self.visualization = DataVisualization()
        
        # Connect visualization signals
        self.particle_position_updated.connect(self.visualization.add_position)
        self.foraging_agent.rl_reward_received.connect(self.visualization.add_reward)
        self.foraging_agent.rl_decision_made.connect(self._on_rl_decision_for_visualization)
        
        # Start camera acquisition
        self.camera.start_acquisition()
        
        # Start data logging
        self.data_logger.start_session()
        
        self.logger.info("All systems initialized successfully")
        return True
        
    def _on_rl_reward_received(self, reward: float):
        """Handle RL reward received"""
        self.update_status.emit(f"Reward: {reward:.2f}")
        self.visualization.update_visualization()
    
    def _on_rl_episode_completed(self, episode: int, total_reward: float):
        """Handle RL episode completed"""
        self.update_status.emit(f"Episode {episode} completed, Total Reward: {total_reward:.2f}")
        self.visualization.update_visualization()
    
    def _on_rl_decision_for_visualization(self, decision: dict):
        """Handle RL decision for visualization"""
        if 'target_positions' in decision:
            self.visualization.set_target_positions(decision['target_positions'])
        self.visualization.update_visualization()
    
    def shutdown(self):
        """Clean shutdown of all components"""
        self.logger.info("Shutting down Foraging Control System")
        
        # Shutdown order: RL -> Camera -> Hardware -> Data
        self.foraging_agent.shutdown()
        self.camera.shutdown()
        self.aod_controller.shutdown()
        self.adwin.shutdown()
        self.data_logger.end_session()
        
        self.logger.info("System shutdown complete")


def main():
    """Main entry point"""
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('foraging_control.log'),
            logging.StreamHandler()
        ]
    )
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("PyQt Foraging Control")
    app.setOrganizationName("OpticalRL")
    app.setOrganizationDomain("opticalrl.org")
    
    # Create and start main application
    foraging_app = ForagingControlApp()
    
    if not foraging_app.start():
        sys.exit(1)
    
    # Create and show main window
    main_window = MainWindow(foraging_app)
    
    # Enable UI now that everything is initialized
    main_window._set_ui_enabled(True)
    main_window._log_status("System ready - UI enabled")
    
    main_window.show()
    
    # Execute application
    exit_code = app.exec_()
    
    # Clean shutdown
    foraging_app.shutdown()
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
"""
Camera Interface for PyQt Foraging Control System

Handles camera connectivity and image acquisition for particle tracking.
"""

import logging
import cv2
import numpy as np
from PyQt5.QtCore import QObject, pyqtSignal, QTimer
from PyQt5.QtGui import QImage, QPixmap
from typing import Optional


class CameraInterface(QObject):
    """
    Camera interface for image acquisition and display
    """
    
    # Signals for image updates
    image_updated = pyqtSignal(QImage)
    camera_error = pyqtSignal(str)
    camera_status_changed = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(__name__)
        self.camera = None
        self.camera_index = 0
        self.is_running = False
        self.simulation_mode = False
        self.simulation_timer = QTimer()
        self.simulation_timer.timeout.connect(self._generate_simulation_frame)
        
        # Camera parameters
        self.width = 640
        self.height = 480
        self.fps = 30
    
    def initialize(self, camera_index: int = 0, simulation: bool = False) -> bool:
        """Initialize camera interface"""
        self.camera_index = camera_index
        self.simulation_mode = simulation
        
        try:
            if self.simulation_mode:
                self.logger.info("Camera initialized in simulation mode")
                self.camera_status_changed.emit("Simulation Mode")
                self.is_running = True
                return True
            
            # Try to open real camera
            self.camera = cv2.VideoCapture(self.camera_index)
            
            if not self.camera.isOpened():
                self.logger.warning(f"Camera {self.camera_index} not found")
                self.camera_error.emit(f"Camera {self.camera_index} not available")
                return False
            
            # Set camera parameters
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.camera.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Get actual parameters
            self.width = int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.fps = self.camera.get(cv2.CAP_PROP_FPS)
            
            self.logger.info(f"Camera initialized: {self.width}x{self.height} @ {self.fps:.1f}fps")
            self.camera_status_changed.emit(f"Connected: {self.width}x{self.height}")
            self.is_running = True
            return True
            
        except Exception as e:
            self.logger.error(f"Camera initialization failed: {str(e)}")
            self.camera_error.emit(f"Initialization failed: {str(e)}")
            return False
    
    def start_acquisition(self):
        """Start camera acquisition"""
        if not self.is_running:
            self.logger.warning("Camera not initialized")
            return False
            
        try:
            if self.simulation_mode:
                # Start simulation timer
                self.simulation_timer.start(1000 // 30)  # ~30 fps
                self.logger.info("Simulation acquisition started")
                return True
            
            # For real camera, we'll use a timer to grab frames
            self.acquisition_timer = QTimer()
            self.acquisition_timer.timeout.connect(self._grab_frame)
            self.acquisition_timer.start(1000 // self.fps)
            
            self.logger.info("Camera acquisition started")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start acquisition: {str(e)}")
            return False
    
    def _grab_frame(self):
        """Grab frame from real camera"""
        try:
            if self.camera is None or not self.camera.isOpened():
                return
            
            ret, frame = self.camera.read()
            if ret:
                self._process_frame(frame)
            
        except Exception as e:
            self.logger.error(f"Error grabbing frame: {str(e)}")
    
    def _generate_simulation_frame(self):
        """Generate simulation frame"""
        try:
            # Create a blank frame
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            
            # Add some simulation content
            cv2.putText(frame, "Simulation Mode", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Add a moving particle simulation
            import time
            t = time.time() * 2
            x = int(self.width/2 + self.width/3 * np.sin(t))
            y = int(self.height/2 + self.height/3 * np.cos(t*0.7))
            
            cv2.circle(frame, (x, y), 10, (0, 0, 255), -1)
            cv2.putText(frame, f"X: {x}, Y: {y}", (50, 100), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            self._process_frame(frame)
            
        except Exception as e:
            self.logger.error(f"Error generating simulation frame: {str(e)}")
    
    def _process_frame(self, frame: np.ndarray):
        """Process frame and emit as Qt image"""
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Convert to QImage
            h, w, ch = rgb_frame.shape
            bytes_per_line = ch * w
            qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
            
            # Emit the image
            self.image_updated.emit(qt_image)
            
        except Exception as e:
            self.logger.error(f"Error processing frame: {str(e)}")
    
    def stop_acquisition(self):
        """Stop camera acquisition"""
        try:
            if self.simulation_mode:
                self.simulation_timer.stop()
            else:
                if hasattr(self, 'acquisition_timer'):
                    self.acquisition_timer.stop()
            
            self.logger.info("Camera acquisition stopped")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to stop acquisition: {str(e)}")
            return False
    
    def shutdown(self):
        """Clean shutdown of camera interface"""
        self.logger.info("Shutting down camera interface")
        
        try:
            # Stop acquisition
            self.stop_acquisition()
            
            # Release camera
            if self.camera is not None:
                self.camera.release()
                self.camera = None
            
            self.is_running = False
            self.camera_status_changed.emit("Disconnected")
            self.logger.info("Camera interface shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Camera shutdown error: {str(e)}")
    
    def get_current_frame(self) -> Optional[np.ndarray]:
        """Get current frame (for processing)"""
        if self.simulation_mode:
            # Return a blank frame for simulation
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            return frame
        
        if self.camera is not None and self.camera.isOpened():
            ret, frame = self.camera.read()
            if ret:
                return frame
        
        return None
    
    def set_camera_index(self, index: int) -> bool:
        """Set camera index"""
        if self.is_running:
            self.logger.warning("Cannot change camera index while running")
            return False
            
        self.camera_index = index
        self.logger.info(f"Camera index set to {index}")
        return True
    
    def set_simulation_mode(self, simulation: bool):
        """Set simulation mode"""
        if self.is_running:
            self.logger.warning("Cannot change simulation mode while running")
            return False
            
        self.simulation_mode = simulation
        self.logger.info(f"Simulation mode set to {simulation}")
        return True
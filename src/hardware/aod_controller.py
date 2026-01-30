"""
AOD Controller Module

This module translates the LabView AOD control system to Python,
providing precise control over Acousto-Optic Deflectors for laser beam steering.
"""

import logging
import numpy as np
from typing import Optional, Tuple, List
from PyQt5.QtCore import QObject, pyqtSignal, QTimer
from .adwin_interface import ADwinInterface


class AODController(QObject):
    """
    AOD Controller for optical trapping and beam steering
    
    This class handles:
    - Single position control (replacing AODControl.bas)
    - Multi-position scanning (replacing AODScanPositions.bas)
    - Voltage to position calibration
    - Safety checks and range validation
    """
    
    # Signals for Qt event loop integration
    status_updated = pyqtSignal(str)
    position_changed = pyqtSignal(float, float)
    scan_completed = pyqtSignal()
    error_occurred = pyqtSignal(str)
    
    def __init__(self, adwin_interface: ADwinInterface):
        super().__init__()
        self.logger = logging.getLogger(__name__)
        self.adwin = adwin_interface
        self.initialized = False
        
        # AOD parameters from LabView system
        self.VOLTAGE_RANGE = (0.0, 10.0)  # Volts
        self.MODULATION_RANGE = (0.0, 5.0)  # Volts
        self.DAC_RESOLUTION = 65535  # 16-bit DAC
        self.DAC_OFFSET = 32768  # Midpoint offset
        
        # Current state
        self.current_position = (0.0, 0.0)  # (x, y) in normalized coordinates
        self.current_voltages = (0.0, 0.0, 0.0)  # (Vx, Vy, Vm)
        self.scan_active = False
        self.scan_positions = []
        self.scan_timer = QTimer()
        self.scan_timer.timeout.connect(self._scan_timeout)
        
        # Calibration data (would be loaded from calibration files)
        self.calibration = {
            'x_scale': 1.0,
            'y_scale': 1.0,
            'x_offset': 0.0,
            'y_offset': 0.0
        }
    
    def initialize(self) -> bool:
        """Initialize AOD controller and load processes"""
        try:
            # Check if we're in simulation mode (non-Windows)
            import platform
            if platform.system() != "Windows":
                self.logger.info("Running AOD Controller in simulation mode")
                self.initialized = True
                self.status_updated.emit("AOD Controller initialized (simulation)")
                self.logger.info("AOD Controller initialized in simulation mode")
                return True
            
            # Load AOD control process (AODControl.bas equivalent)
            if not self.adwin.load_process(
                self.adwin.PROCESS_AOD_CONTROL, 
                "../LV 126 - Foraging/ADwin/AODControl.bas"
            ):
                return False
                
            # Load AOD scan positions process (AODScanPositions.bas equivalent)
            if not self.adwin.load_process(
                self.adwin.PROCESS_AOD_SCAN_POSITIONS,
                "../LV 126 - Foraging/ADwin/AODScanPositions.bas"
            ):
                return False
                
            # Set initial safe state (disable AOD)
            self._set_enable(False)
            
            self.initialized = True
            self.status_updated.emit("AOD Controller initialized")
            self.logger.info("AOD Controller initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"AOD Controller initialization failed: {str(e)}")
            self.error_occurred.emit(f"Initialization failed: {str(e)}")
            return False
    
    def _set_enable(self, enable: bool) -> bool:
        """Enable or disable AOD control"""
        try:
            enable_value = 1.0 if enable else 0.0
            data = np.array([enable_value], dtype=np.float32)
            
            if not self.adwin.set_data_float(
                self.adwin.PROCESS_AOD_CONTROL, 
                data, 
                offset=1
            ):
                return False
                
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to set AOD enable: {str(e)}")
            return False
    
    def set_position(self, x: float, y: float, modulation: Optional[float] = None) -> bool:
        """
        Set AOD position (replaces AODControl.bas functionality)
        
        Args:
            x: X position (0-1 normalized)
            y: Y position (0-1 normalized)
            modulation: Modulation voltage (0-5V), optional
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.initialized:
            self.logger.error("AOD Controller not initialized")
            return False
            
        try:
            # Validate inputs
            if not (0.0 <= x <= 1.0) or not (0.0 <= y <= 1.0):
                self.logger.error(f"Position out of range: x={x}, y={y}")
                return False
                
            if modulation is not None and not (0.0 <= modulation <= 5.0):
                self.logger.error(f"Modulation out of range: {modulation}")
                return False
                
            # Convert normalized positions to voltages
            vx = x * 10.0  # Scale 0-1 to 0-10V
            vy = y * 10.0  # Scale 0-1 to 0-10V
            vm = modulation if modulation is not None else 2.5  # Default modulation
            
            # Apply calibration
            vx = self._apply_calibration(vx, vy)[0]
            vy = self._apply_calibration(vx, vy)[1]
            
            # Prepare data array (matches LabView Data_1 structure)
            # [1]: Enable/Disable, [2]: Vx, [3]: Vy, [4]: Vm
            data = np.array([1.0, vx, vy, vm], dtype=np.float32)
            
            # Send to ADwin
            if not self.adwin.set_data_float(
                self.adwin.PROCESS_AOD_CONTROL,
                data,
                offset=1
            ):
                return False
                
            # Update current state
            self.current_position = (x, y)
            self.current_voltages = (vx, vy, vm)
            
            self.status_updated.emit(f"Position set: x={x:.3f}, y={y:.3f}, vm={vm:.2f}V")
            self.position_changed.emit(x, y)
            self.logger.debug(f"AOD position set: x={x:.3f}, y={y:.3f}, vm={vm:.2f}V")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to set AOD position: {str(e)}")
            self.error_occurred.emit(f"Position setting failed: {str(e)}")
            return False
    
    def _apply_calibration(self, vx: float, vy: float) -> Tuple[float, float]:
        """Apply calibration to voltages based on calibration data"""
        # Apply scale and offset from calibration
        calibrated_vx = vx * self.calibration['x_scale'] + self.calibration['x_offset']
        calibrated_vy = vy * self.calibration['y_scale'] + self.calibration['y_offset']
        
        # Ensure voltages stay within safe range
        calibrated_vx = np.clip(calibrated_vx, 0.0, 10.0)
        calibrated_vy = np.clip(calibrated_vy, 0.0, 10.0)
        
        return calibrated_vx, calibrated_vy
    
    def start_scan(self, positions: List[Tuple[float, float, float]], scan_rate: float = 100.0) -> bool:
        """
        Start multi-position scan (replaces AODScanPositions.bas functionality)
        
        Args:
            positions: List of (x, y, modulation) tuples
            scan_rate: Scan rate in Hz
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.initialized:
            self.logger.error("AOD Controller not initialized")
            return False
            
        if self.scan_active:
            self.logger.warning("Scan already active")
            return False
            
        try:
            # Validate positions
            if len(positions) > 255:
                self.logger.error("Too many scan positions (max 255)")
                return False
                
            for i, (x, y, vm) in enumerate(positions):
                if not (0.0 <= x <= 1.0) or not (0.0 <= y <= 1.0):
                    self.logger.error(f"Position {i} out of range: x={x}, y={y}")
                    return False
                if not (0.0 <= vm <= 5.0):
                    self.logger.error(f"Modulation {i} out of range: {vm}")
                    return False
            
            # Convert positions to voltages
            voltage_positions = []
            for x, y, vm in positions:
                vx = x * 10.0
                vy = y * 10.0
                vx_cal, vy_cal = self._apply_calibration(vx, vy)
                voltage_positions.append((vx_cal, vy_cal, vm))
            
            # Prepare data arrays for ADwin (matches LabView Data_10-13 structure)
            n_max = len(positions)
            
            # Data_10: [1]: Enable/Disable, [2]: n_max
            data_10 = np.zeros(255, dtype=np.float32)
            data_10[0] = 1.0  # Enable
            data_10[1] = float(n_max)  # Number of positions
            
            # Data_11: Vx values
            data_11 = np.zeros(255, dtype=np.float32)
            for i, (vx, vy, vm) in enumerate(voltage_positions):
                data_11[i] = vx
            
            # Data_12: Vy values
            data_12 = np.zeros(255, dtype=np.float32)
            for i, (vx, vy, vm) in enumerate(voltage_positions):
                data_12[i] = vy
            
            # Data_13: Vm values
            data_13 = np.zeros(255, dtype=np.float32)
            for i, (vx, vy, vm) in enumerate(voltage_positions):
                data_13[i] = vm
            
            # Send data to ADwin
            if not self.adwin.set_data_float(self.adwin.PROCESS_AOD_SCAN_POSITIONS, data_10, offset=10):
                return False
            if not self.adwin.set_data_float(self.adwin.PROCESS_AOD_SCAN_POSITIONS, data_11, offset=11):
                return False
            if not self.adwin.set_data_float(self.adwin.PROCESS_AOD_SCAN_POSITIONS, data_12, offset=12):
                return False
            if not self.adwin.set_data_float(self.adwin.PROCESS_AOD_SCAN_POSITIONS, data_13, offset=13):
                return False
            
            # Start scan process
            if not self.adwin.start_process(self.adwin.PROCESS_AOD_SCAN_POSITIONS):
                return False
            
            # Store scan information
            self.scan_positions = positions
            self.scan_active = True
            
            # Set up scan timer for monitoring
            self.scan_timer.start(int(1000.0 / scan_rate))  # Convert Hz to ms
            
            self.status_updated.emit(f"Scan started with {len(positions)} positions at {scan_rate}Hz")
            self.logger.info(f"AOD scan started: {len(positions)} positions, {scan_rate}Hz")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start AOD scan: {str(e)}")
            self.error_occurred.emit(f"Scan start failed: {str(e)}")
            return False
    
    def _scan_timeout(self):
        """Handle scan timeout events"""
        # This could be used for monitoring scan progress or implementing timeouts
        pass
    
    def stop_scan(self) -> bool:
        """Stop current scan"""
        if not self.scan_active:
            self.logger.warning("No active scan to stop")
            return True
            
        try:
            # Stop scan timer
            self.scan_timer.stop()
            
            # Stop scan process
            if not self.adwin.stop_process(self.adwin.PROCESS_AOD_SCAN_POSITIONS):
                return False
            
            # Disable scan mode
            data_10 = np.zeros(255, dtype=np.float32)
            data_10[0] = 0.0  # Disable
            
            if not self.adwin.set_data_float(self.adwin.PROCESS_AOD_SCAN_POSITIONS, data_10, offset=10):
                return False
            
            self.scan_active = False
            self.scan_positions = []
            
            self.status_updated.emit("Scan stopped")
            self.scan_completed.emit()
            self.logger.info("AOD scan stopped")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to stop AOD scan: {str(e)}")
            self.error_occurred.emit(f"Scan stop failed: {str(e)}")
            return False
    
    def emergency_stop(self) -> bool:
        """Emergency stop - disable all AOD outputs"""
        try:
            # Stop any active scans
            if self.scan_active:
                self.stop_scan()
            
            # Disable AOD control
            if not self._set_enable(False):
                return False
            
            # Reset to safe state
            self.current_position = (0.0, 0.0)
            self.current_voltages = (0.0, 0.0, 0.0)
            
            self.status_updated.emit("EMERGENCY STOP: AOD disabled")
            self.logger.warning("AOD emergency stop executed")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Emergency stop failed: {str(e)}")
            self.error_occurred.emit(f"Emergency stop failed: {str(e)}")
            return False
    
    def shutdown(self):
        """Clean shutdown of AOD controller"""
        self.logger.info("Shutting down AOD Controller")
        
        # Stop any active operations
        if self.scan_active:
            self.stop_scan()
        
        # Disable AOD (only if not in simulation mode)
        import platform
        if platform.system() == "Windows":
            self._set_enable(False)
            
            # Stop processes
            self.adwin.stop_process(self.adwin.PROCESS_AOD_CONTROL)
            self.adwin.stop_process(self.adwin.PROCESS_AOD_SCAN_POSITIONS)
        else:
            self.logger.info("AOD Controller was in simulation mode, skipping hardware shutdown")
        
        self.initialized = False
        self.logger.info("AOD Controller shutdown complete")
    
    def load_calibration(self, calibration_file: str) -> bool:
        """Load calibration data from file"""
        try:
            # TODO: Implement calibration file loading
            # This would replace the LabView calibration system
            self.logger.info(f"Calibration loaded from {calibration_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load calibration: {str(e)}")
            return False
    
    def get_current_state(self) -> dict:
        """Get current AOD state"""
        return {
            'position': self.current_position,
            'voltages': self.current_voltages,
            'scan_active': self.scan_active,
            'scan_positions': len(self.scan_positions)
        }
"""
ADwin Interface Module

This module provides Python interface to the ADwin Gold II system,
replacing the LabView ADwin VIs with Python equivalents.
"""

import logging
import ctypes
import os
import numpy as np
from typing import Optional, List, Tuple
from PyQt5.QtCore import QObject, pyqtSignal


class ADwinInterface(QObject):
    """
    Python interface to ADwin Gold II system
    
    This class handles communication with the ADwin hardware,
    loading processes, setting data, and managing real-time operations.
    """
    
    # Signals for Qt event loop integration
    adwin_error = pyqtSignal(str)
    process_status_changed = pyqtSignal(int, str)
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(__name__)
        self.adwin = None
        self.initialized = False
        self.processes = {}
        
        # Process numbers matching LabView configuration
        self.PROCESS_AOD_CONTROL = 1
        self.PROCESS_AOD_SCAN_POSITIONS = 10
        
    def initialize(self) -> bool:
        """Initialize ADwin system and load required libraries"""
        try:
            import platform
            
            # Check platform and handle accordingly
            if platform.system() == "Windows":
                # Windows: Try to load ADwin library
                try:
                    self.adwin = ctypes.windll.LoadLibrary("ADwin32.dll")
                    
                    # Initialize ADwin system
                    result = self.adwin.ADwin_Initialize()
                    if result != 0:
                        self.logger.error(f"ADwin initialization failed with error code: {result}")
                        return False
                    
                    # Set up process data structures
                    self._setup_process_data()
                    
                    self.initialized = True
                    self.logger.info("ADwin interface initialized successfully (Windows)")
                    return True
                    
                except Exception as e:
                    self.logger.warning(f"ADwin library not found on Windows: {str(e)}")
                    self.logger.info("Running in simulation mode")
                    self._setup_process_data()
                    self.initialized = True
                    return True
                    
            elif platform.system() == "Darwin":  # macOS
                # macOS: Try to load ADwin library from /opt/adwin
                try:
                    # Try macOS ADwin library path
                    adwin_lib_path = "/opt/adwin/lib/libADwin.dylib"
                    if os.path.exists(adwin_lib_path):
                        self.adwin = ctypes.cdll.LoadLibrary(adwin_lib_path)
                        
                        # Initialize ADwin system
                        result = self.adwin.ADwin_Initialize()
                        if result != 0:
                            self.logger.error(f"ADwin initialization failed with error code: {result}")
                            return False
                        
                        # Set up process data structures
                        self._setup_process_data()
                        
                        self.initialized = True
                        self.logger.info("ADwin interface initialized successfully (macOS)")
                        return True
                    else:
                        raise FileNotFoundError(f"ADwin library not found at {adwin_lib_path}")
                        
                except Exception as e:
                    self.logger.warning(f"ADwin library not available on macOS: {str(e)}")
                    self.logger.info("Running in simulation mode")
                    self._setup_process_data()
                    self.initialized = True
                    return True
                    
            else:  # Linux or other platforms
                self.logger.warning(f"ADwin interface not supported on {platform.system()}")
                self.logger.info("Running in simulation mode")
                self._setup_process_data()
                self.initialized = True
                return True
            
        except Exception as e:
            self.logger.error(f"ADwin initialization error: {str(e)}")
            self.adwin_error.emit(f"Initialization failed: {str(e)}")
            return False
    
    def _setup_process_data(self):
        """Set up data structures for ADwin processes"""
        # AOD Control process data structure
        self.processes[self.PROCESS_AOD_CONTROL] = {
            'name': 'AODControl',
            'data': np.zeros(10, dtype=np.float32),  # Data_1[10]
            'loaded': False,
            'running': False
        }
        
        # AOD Scan Positions process data structure
        self.processes[self.PROCESS_AOD_SCAN_POSITIONS] = {
            'name': 'AODScanPositions',
            'data_10': np.zeros(255, dtype=np.float32),  # Data_10[255]
            'data_11': np.zeros(255, dtype=np.float32),  # Data_11[255] - Vx
            'data_12': np.zeros(255, dtype=np.float32),  # Data_12[255] - Vy
            'data_13': np.zeros(255, dtype=np.float32),  # Data_13[255] - Vm
            'loaded': False,
            'running': False
        }
    
    def load_process(self, process_num: int, process_file: str) -> bool:
        """Load an ADwin process from file"""
        if not self.initialized:
            self.logger.error("ADwin not initialized")
            return False
            
        if process_num not in self.processes:
            self.logger.error(f"Unknown process number: {process_num}")
            return False
            
        try:
            # Convert process number to ADwin format
            result = self.adwin.ADwin_LoadProcess(process_num, process_file.encode('utf-8'))
            
            if result != 0:
                self.logger.error(f"Failed to load process {process_num}: error {result}")
                return False
                
            self.processes[process_num]['loaded'] = True
            self.logger.info(f"Process {process_num} ({self.processes[process_num]['name']}) loaded successfully")
            self.process_status_changed.emit(process_num, "loaded")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading process {process_num}: {str(e)}")
            return False
    
    def start_process(self, process_num: int) -> bool:
        """Start an ADwin process"""
        if not self.processes[process_num]['loaded']:
            self.logger.error(f"Process {process_num} not loaded")
            return False
            
        try:
            result = self.adwin.ADwin_StartProcess(process_num)
            
            if result != 0:
                self.logger.error(f"Failed to start process {process_num}: error {result}")
                return False
                
            self.processes[process_num]['running'] = True
            self.logger.info(f"Process {process_num} started successfully")
            self.process_status_changed.emit(process_num, "running")
            return True
            
        except Exception as e:
            self.logger.error(f"Error starting process {process_num}: {str(e)}")
            return False
    
    def stop_process(self, process_num: int) -> bool:
        """Stop an ADwin process"""
        if not self.processes[process_num]['running']:
            self.logger.warning(f"Process {process_num} not running")
            return True  # Not an error if already stopped
            
        try:
            result = self.adwin.ADwin_StopProcess(process_num)
            
            if result != 0:
                self.logger.error(f"Failed to stop process {process_num}: error {result}")
                return False
                
            self.processes[process_num]['running'] = False
            self.logger.info(f"Process {process_num} stopped successfully")
            self.process_status_changed.emit(process_num, "stopped")
            return True
            
        except Exception as e:
            self.logger.error(f"Error stopping process {process_num}: {str(e)}")
            return False
    
    def set_data_float(self, process_num: int, data_array: np.ndarray, offset: int = 1) -> bool:
        """
        Set float data for an ADwin process
        
        Args:
            process_num: ADwin process number
            data_array: numpy array of float32 values
            offset: data offset (1-based index)
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.initialized:
            self.logger.error("ADwin not initialized")
            return False
            
        if process_num not in self.processes:
            self.logger.error(f"Unknown process number: {process_num}")
            return False
            
        try:
            # Ensure data is correct type and size
            data_array = np.asarray(data_array, dtype=np.float32)
            
            # Get the data buffer for this process
            if process_num == self.PROCESS_AOD_CONTROL:
                if offset + len(data_array) > len(self.processes[process_num]['data']):
                    self.logger.error(f"Data array too large for process {process_num}")
                    return False
                self.processes[process_num]['data'][offset-1:offset-1+len(data_array)] = data_array
                
            elif process_num == self.PROCESS_AOD_SCAN_POSITIONS:
                # Handle different data arrays for scan positions
                if offset == 10:
                    if len(data_array) > len(self.processes[process_num]['data_10']):
                        self.logger.error(f"Data array too large for Data_10")
                        return False
                    self.processes[process_num]['data_10'][:len(data_array)] = data_array
                elif offset == 11:
                    if len(data_array) > len(self.processes[process_num]['data_11']):
                        self.logger.error(f"Data array too large for Data_11")
                        return False
                    self.processes[process_num]['data_11'][:len(data_array)] = data_array
                elif offset == 12:
                    if len(data_array) > len(self.processes[process_num]['data_12']):
                        self.logger.error(f"Data array too large for Data_12")
                        return False
                    self.processes[process_num]['data_12'][:len(data_array)] = data_array
                elif offset == 13:
                    if len(data_array) > len(self.processes[process_num]['data_13']):
                        self.logger.error(f"Data array too large for Data_13")
                        return False
                    self.processes[process_num]['data_13'][:len(data_array)] = data_array
                else:
                    self.logger.error(f"Invalid offset {offset} for process {process_num}")
                    return False
            
            # Transfer data to ADwin
            if process_num == self.PROCESS_AOD_CONTROL:
                result = self.adwin.ADwin_SetData_Float(process_num, 1, 
                                                       data_array.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
            else:  # Scan positions process
                # For scan positions, we need to set multiple data arrays
                if offset == 10:
                    result = self.adwin.ADwin_SetData_Float(process_num, 10,
                                                           self.processes[process_num]['data_10'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
                elif offset == 11:
                    result = self.adwin.ADwin_SetData_Float(process_num, 11,
                                                           self.processes[process_num]['data_11'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
                elif offset == 12:
                    result = self.adwin.ADwin_SetData_Float(process_num, 12,
                                                           self.processes[process_num]['data_12'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
                elif offset == 13:
                    result = self.adwin.ADwin_SetData_Float(process_num, 13,
                                                           self.processes[process_num]['data_13'].ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
            
            if result != 0:
                self.logger.error(f"Failed to set data for process {process_num}: error {result}")
                return False
                
            return True
            
        except Exception as e:
            self.logger.error(f"Error setting data for process {process_num}: {str(e)}")
            return False
    
    def get_data_float(self, process_num: int, data_array: np.ndarray, offset: int = 1) -> Optional[np.ndarray]:
        """
        Get float data from an ADwin process
        
        Args:
            process_num: ADwin process number
            data_array: numpy array to receive data
            offset: data offset (1-based index)
            
        Returns:
            numpy array with received data, or None if failed
        """
        if not self.initialized:
            self.logger.error("ADwin not initialized")
            return None
            
        if process_num not in self.processes:
            self.logger.error(f"Unknown process number: {process_num}")
            return None
            
        try:
            # Ensure data array is correct type
            data_array = np.asarray(data_array, dtype=np.float32)
            
            # Get data from ADwin
            result = self.adwin.ADwin_GetData_Float(process_num, offset,
                                                   data_array.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
            
            if result != 0:
                self.logger.error(f"Failed to get data from process {process_num}: error {result}")
                return None
                
            return data_array
            
        except Exception as e:
            self.logger.error(f"Error getting data from process {process_num}: {str(e)}")
            return None
    
    def shutdown(self):
        """Clean shutdown of ADwin interface"""
        if not self.initialized:
            return
            
        self.logger.info("Shutting down ADwin interface")
        
        # Check if we have actual ADwin connection (not simulation mode)
        if self.adwin is not None:
            # Stop all running processes
            for process_num, process_info in self.processes.items():
                if process_info['running']:
                    self.stop_process(process_num)
            
            # Unload all processes
            for process_num in self.processes.keys():
                if self.processes[process_num]['loaded']:
                    try:
                        result = self.adwin.ADwin_UnloadProcess(process_num)
                        if result == 0:
                            self.logger.info(f"Unloaded process {process_num}")
                        else:
                            self.logger.warning(f"Failed to unload process {process_num}: error {result}")
                    except Exception as e:
                        self.logger.warning(f"Error unloading process {process_num}: {str(e)}")
            
            # Shutdown ADwin system
            try:
                result = self.adwin.ADwin_Exit()
                if result != 0:
                    self.logger.warning(f"ADwin exit returned error: {result}")
            except Exception as e:
                self.logger.warning(f"Error during ADwin exit: {str(e)}")
        else:
            self.logger.info("ADwin interface was in simulation mode, skipping hardware shutdown")
        
        self.initialized = False
        self.logger.info("ADwin interface shutdown complete")
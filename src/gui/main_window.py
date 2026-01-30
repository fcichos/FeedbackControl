"""
Main Window for PyQt Foraging Control System

This module provides the main GUI interface, replacing the LabView front panel
with a PyQt-based control interface for the optical trapping system.
"""

import logging
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QGroupBox, QLabel, QPushButton, QLineEdit, 
                             QDoubleSpinBox, QSpinBox, QCheckBox, QTextEdit, QTabWidget,
                             QStatusBar, QFileDialog, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon, QPixmap
from typing import Optional


class MainWindow(QMainWindow):
    """
    Main application window for the Foraging Control System
    """
    
    def __init__(self, app_controller):
        super().__init__()
        self.app = app_controller
        self.logger = logging.getLogger(__name__)
        
        # Window setup
        self.setWindowTitle("PyQt Foraging Control System")
        self.setGeometry(100, 100, 1200, 800)
        
        # Create central widget and main layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # Create horizontal layout for camera (left) and tabs (right)
        self.main_layout = QHBoxLayout()
        self.central_widget.setLayout(self.main_layout)
        
        # Create camera panel (left side - 60% width)
        self.camera_panel = self._create_camera_panel()
        self.main_layout.addWidget(self.camera_panel, stretch=2)
        
        # Create tabs panel (right side - 40% width)
        self.tabs_panel = QWidget()
        self.tabs_panel_layout = QVBoxLayout()
        self.tabs_panel.setLayout(self.tabs_panel_layout)
        self.main_layout.addWidget(self.tabs_panel, stretch=3)
        
        # Create main tabs
        self.tabs = QTabWidget()
        self.tabs_panel_layout.addWidget(self.tabs)
        
        # Create tab widgets
        self.control_tab = self._create_control_tab()
        self.monitoring_tab = self._create_monitoring_tab()
        self.rl_tab = self._create_rl_tab()
        self.settings_tab = self._create_settings_tab()
        
        # Add tabs
        self.tabs.addTab(self.control_tab, "Control")
        self.tabs.addTab(self.monitoring_tab, "Monitoring")
        self.tabs.addTab(self.rl_tab, "RL Control")
        self.tabs.addTab(self.settings_tab, "Settings")
        
        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("System initializing...")
        
        # Connect signals
        self._connect_signals()
        
        # Initialize UI state
        self._initialize_ui()
    
    def _create_control_tab(self) -> QWidget:
        """Create the control tab with AOD control interfaces"""
        control_widget = QWidget()
        control_layout = QVBoxLayout()
        control_widget.setLayout(control_layout)
        
        # AOD Position Control Group
        aod_group = QGroupBox("AOD Position Control")
        aod_layout = QVBoxLayout()
        aod_group.setLayout(aod_layout)
        
        # Position controls
        pos_layout = QHBoxLayout()
        
        # X Position
        x_layout = QVBoxLayout()
        x_label = QLabel("X Position (0-1):")
        self.x_spinbox = QDoubleSpinBox()
        self.x_spinbox.setRange(0.0, 1.0)
        self.x_spinbox.setSingleStep(0.01)
        self.x_spinbox.setValue(0.5)
        x_layout.addWidget(x_label)
        x_layout.addWidget(self.x_spinbox)
        
        # Y Position
        y_layout = QVBoxLayout()
        y_label = QLabel("Y Position (0-1):")
        self.y_spinbox = QDoubleSpinBox()
        self.y_spinbox.setRange(0.0, 1.0)
        self.y_spinbox.setSingleStep(0.01)
        self.y_spinbox.setValue(0.5)
        y_layout.addWidget(y_label)
        y_layout.addWidget(self.y_spinbox)
        
        # Modulation
        mod_layout = QVBoxLayout()
        mod_label = QLabel("Modulation (0-5V):")
        self.mod_spinbox = QDoubleSpinBox()
        self.mod_spinbox.setRange(0.0, 5.0)
        self.mod_spinbox.setSingleStep(0.1)
        self.mod_spinbox.setValue(2.5)
        mod_layout.addWidget(mod_label)
        mod_layout.addWidget(self.mod_spinbox)
        
        pos_layout.addLayout(x_layout)
        pos_layout.addLayout(y_layout)
        pos_layout.addLayout(mod_layout)
        aod_layout.addLayout(pos_layout)
        
        # Control buttons
        button_layout = QHBoxLayout()
        self.set_position_btn = QPushButton("Set Position")
        self.set_position_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        self.enable_aod_btn = QPushButton("Enable AOD")
        self.enable_aod_btn.setCheckable(True)
        self.emergency_stop_btn = QPushButton("EMERGENCY STOP")
        self.emergency_stop_btn.setStyleSheet("background-color: #f44336; color: white;")
        
        button_layout.addWidget(self.set_position_btn)
        button_layout.addWidget(self.enable_aod_btn)
        button_layout.addWidget(self.emergency_stop_btn)
        aod_layout.addLayout(button_layout)
        
        # Current state display
        state_layout = QHBoxLayout()
        self.current_state_label = QLabel("Current State: Disabled")
        state_layout.addWidget(self.current_state_label)
        aod_layout.addLayout(state_layout)
        
        control_layout.addWidget(aod_group)
        
        # Scan Control Group
        scan_group = QGroupBox("Scan Control")
        scan_layout = QVBoxLayout()
        scan_group.setLayout(scan_layout)
        
        # Scan position table (simplified for now)
        scan_control_layout = QHBoxLayout()
        self.add_scan_position_btn = QPushButton("Add Position")
        self.clear_scan_btn = QPushButton("Clear Scan")
        self.start_scan_btn = QPushButton("Start Scan")
        self.stop_scan_btn = QPushButton("Stop Scan")
        
        scan_control_layout.addWidget(self.add_scan_position_btn)
        scan_control_layout.addWidget(self.clear_scan_btn)
        scan_control_layout.addWidget(self.start_scan_btn)
        scan_control_layout.addWidget(self.stop_scan_btn)
        scan_layout.addLayout(scan_control_layout)
        
        # Scan parameters
        scan_params_layout = QHBoxLayout()
        scan_rate_label = QLabel("Scan Rate (Hz):")
        self.scan_rate_spinbox = QDoubleSpinBox()
        self.scan_rate_spinbox.setRange(1.0, 1000.0)
        self.scan_rate_spinbox.setValue(100.0)
        scan_params_layout.addWidget(scan_rate_label)
        scan_params_layout.addWidget(self.scan_rate_spinbox)
        scan_layout.addLayout(scan_params_layout)
        
        control_layout.addWidget(scan_group)
        
        return control_widget
    
    def _create_monitoring_tab(self) -> QWidget:
        """Create the monitoring tab with system status and logs"""
        monitoring_widget = QWidget()
        monitoring_layout = QVBoxLayout()
        monitoring_widget.setLayout(monitoring_layout)
        
        # System Status Group
        status_group = QGroupBox("System Status")
        status_layout = QVBoxLayout()
        status_group.setLayout(status_layout)
        
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setStyleSheet("background-color: #f5f5f5;")
        status_layout.addWidget(self.status_text)
        
        monitoring_layout.addWidget(status_group)
        
        # Data Visualization Group
        viz_group = QGroupBox("Data Visualization")
        viz_layout = QVBoxLayout()
        viz_group.setLayout(viz_layout)
        
        # Create visualization widget
        self.visualization_widget = self.app.visualization.create_visualization_widget()
        viz_layout.addWidget(self.visualization_widget)
        
        # Visualization controls
        viz_control_layout = QHBoxLayout()
        self.clear_viz_btn = QPushButton("Clear Data")
        self.clear_viz_btn.clicked.connect(self._on_clear_visualization)
        viz_control_layout.addWidget(self.clear_viz_btn)
        viz_layout.addLayout(viz_control_layout)
        
        monitoring_layout.addWidget(viz_group)
        
        return monitoring_widget
        
    def _create_camera_panel(self) -> QWidget:
        """Create the camera panel for the left side of the main window"""
        camera_panel = QWidget()
        camera_layout = QVBoxLayout()
        camera_panel.setLayout(camera_layout)
        camera_panel.setMinimumWidth(400)
        
        # Camera display label (square aspect ratio)
        self.camera_label = QLabel()
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setStyleSheet("background-color: #000000; border: 2px solid #444;")
        self.camera_label.setMinimumSize(400, 400)
        self.camera_label.setMaximumSize(600, 600)
        self.camera_label.setText("Camera feed will appear here")
        camera_layout.addWidget(self.camera_label, stretch=1)
        
        # Camera controls
        camera_control_group = QGroupBox("Camera Controls")
        camera_control_layout = QVBoxLayout()
        camera_control_group.setLayout(camera_control_layout)
        
        # Camera status and buttons
        control_layout = QHBoxLayout()
        self.camera_start_btn = QPushButton("Start")
        self.camera_start_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        self.camera_stop_btn = QPushButton("Stop")
        self.camera_stop_btn.setStyleSheet("background-color: #f44336; color: white;")
        self.camera_status_label = QLabel("Camera: Not connected")
        
        control_layout.addWidget(self.camera_start_btn)
        control_layout.addWidget(self.camera_stop_btn)
        control_layout.addWidget(self.camera_status_label)
        camera_control_layout.addLayout(control_layout)
        
        # Camera settings
        settings_layout = QHBoxLayout()
        self.camera_simulation_checkbox = QCheckBox("Simulation Mode")
        self.camera_simulation_checkbox.setChecked(True)
        self.camera_simulation_checkbox.stateChanged.connect(self._on_camera_simulation_changed)
        settings_layout.addWidget(self.camera_simulation_checkbox)
        camera_control_layout.addLayout(settings_layout)
        
        camera_layout.addWidget(camera_control_group)
        
        return camera_panel
        
        # System Status Group
        status_group = QGroupBox("System Status")
        status_layout = QVBoxLayout()
        status_group.setLayout(status_layout)
        
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setStyleSheet("background-color: #f5f5f5;")
        status_layout.addWidget(self.status_text)
        
        monitoring_layout.addWidget(status_group)
        
        # Data Visualization Group (placeholder)
        viz_group = QGroupBox("Data Visualization")
        viz_layout = QVBoxLayout()
        viz_group.setLayout(viz_layout)
        
        viz_label = QLabel("Visualization will be implemented using pyqtgraph")
        viz_label.setAlignment(Qt.AlignCenter)
        viz_layout.addWidget(viz_label)
        
        monitoring_layout.addWidget(viz_group)
        
        return monitoring_widget
    
    def _create_rl_tab(self) -> QWidget:
        """Create the RL control tab"""
        rl_widget = QWidget()
        rl_layout = QVBoxLayout()
        rl_widget.setLayout(rl_layout)
        
        # RL Control Group
        rl_group = QGroupBox("Reinforcement Learning Control")
        rl_group_layout = QVBoxLayout()
        rl_group.setLayout(rl_group_layout)
        
        # RL parameters
        rl_params_layout = QHBoxLayout()
        
        # Learning rate
        lr_layout = QVBoxLayout()
        lr_label = QLabel("Learning Rate:")
        self.lr_spinbox = QDoubleSpinBox()
        self.lr_spinbox.setRange(1e-6, 1e-3)
        self.lr_spinbox.setSingleStep(1e-5)
        self.lr_spinbox.setValue(1e-5)
        self.lr_spinbox.setDecimals(6)
        lr_layout.addWidget(lr_label)
        lr_layout.addWidget(self.lr_spinbox)
        
        # Gamma
        gamma_layout = QVBoxLayout()
        gamma_label = QLabel("Discount Factor (γ):")
        self.gamma_spinbox = QDoubleSpinBox()
        self.gamma_spinbox.setRange(0.0, 1.0)
        self.gamma_spinbox.setSingleStep(0.01)
        self.gamma_spinbox.setValue(0.99)
        gamma_layout.addWidget(gamma_label)
        gamma_layout.addWidget(self.gamma_spinbox)
        
        rl_params_layout.addLayout(lr_layout)
        rl_params_layout.addLayout(gamma_layout)
        rl_group_layout.addLayout(rl_params_layout)
        
        # RL control buttons
        rl_button_layout = QHBoxLayout()
        self.start_rl_btn = QPushButton("Start Training")
        self.start_rl_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        self.stop_rl_btn = QPushButton("Stop Training")
        self.stop_rl_btn.setStyleSheet("background-color: #f44336; color: white;")
        self.reset_rl_btn = QPushButton("Reset Agent")
        self.load_model_btn = QPushButton("Load Model")
        self.save_model_btn = QPushButton("Save Model")
        
        rl_button_layout.addWidget(self.start_rl_btn)
        rl_button_layout.addWidget(self.stop_rl_btn)
        rl_button_layout.addWidget(self.reset_rl_btn)
        rl_button_layout.addWidget(self.load_model_btn)
        rl_button_layout.addWidget(self.save_model_btn)
        rl_group_layout.addLayout(rl_button_layout)
        
        # RL status
        rl_status_layout = QHBoxLayout()
        self.rl_status_label = QLabel("RL Status: Not running")
        rl_status_layout.addWidget(self.rl_status_label)
        rl_group_layout.addLayout(rl_status_layout)
        
        rl_layout.addWidget(rl_group)
        
        # Training progress
        progress_group = QGroupBox("Training Progress")
        progress_layout = QVBoxLayout()
        progress_group.setLayout(progress_layout)
        
        self.training_text = QTextEdit()
        self.training_text.setReadOnly(True)
        self.training_text.setStyleSheet("background-color: #f5f5f5;")
        progress_layout.addWidget(self.training_text)
        
        rl_layout.addWidget(progress_group)
        
        return rl_widget
    
    def _create_settings_tab(self) -> QWidget:
        """Create the settings tab"""
        settings_widget = QWidget()
        settings_layout = QVBoxLayout()
        settings_widget.setLayout(settings_layout)
        
        # System Settings Group
        system_group = QGroupBox("System Settings")
        system_layout = QVBoxLayout()
        system_group.setLayout(system_layout)
        
        # Data logging
        logging_layout = QHBoxLayout()
        self.enable_logging_checkbox = QCheckBox("Enable Data Logging")
        self.enable_logging_checkbox.setChecked(True)
        logging_layout.addWidget(self.enable_logging_checkbox)
        system_layout.addLayout(logging_layout)
        
        # Calibration
        calib_layout = QHBoxLayout()
        self.load_calib_btn = QPushButton("Load Calibration")
        self.save_calib_btn = QPushButton("Save Calibration")
        calib_layout.addWidget(self.load_calib_btn)
        calib_layout.addWidget(self.save_calib_btn)
        system_layout.addLayout(calib_layout)
        
        settings_layout.addWidget(system_group)
        
        # Hardware Settings Group
        hw_group = QGroupBox("Hardware Settings")
        hw_layout = QVBoxLayout()
        hw_group.setLayout(hw_layout)
        
        # ADwin settings
        adwin_layout = QHBoxLayout()
        adwin_label = QLabel("ADwin Process Delay (μs):")
        self.adwin_delay_spinbox = QSpinBox()
        self.adwin_delay_spinbox.setRange(1000, 100000)
        self.adwin_delay_spinbox.setValue(150000)
        adwin_layout.addWidget(adwin_label)
        adwin_layout.addWidget(self.adwin_delay_spinbox)
        hw_layout.addLayout(adwin_layout)
        
        settings_layout.addWidget(hw_group)
        
        return settings_widget
    
    def _connect_signals(self):
        """Connect GUI signals to application controller"""
        # Control tab connections
        self.set_position_btn.clicked.connect(self._on_set_position)
        self.enable_aod_btn.toggled.connect(self._on_enable_aod)
        self.emergency_stop_btn.clicked.connect(self._on_emergency_stop)
        
        # Scan control connections
        self.add_scan_position_btn.clicked.connect(self._on_add_scan_position)
        self.clear_scan_btn.clicked.connect(self._on_clear_scan)
        self.start_scan_btn.clicked.connect(self._on_start_scan)
        self.stop_scan_btn.clicked.connect(self._on_stop_scan)
        
        # RL control connections
        self.start_rl_btn.clicked.connect(self._on_start_rl)
        self.stop_rl_btn.clicked.connect(self._on_stop_rl)
        self.reset_rl_btn.clicked.connect(self._on_reset_rl)
        self.load_model_btn.clicked.connect(self._on_load_model)
        self.save_model_btn.clicked.connect(self._on_save_model)
        
        # Settings connections
        self.load_calib_btn.clicked.connect(self._on_load_calibration)
        self.save_calib_btn.clicked.connect(self._on_save_calibration)
        
        # Application signals
        self.app.update_status.connect(self._on_update_status)
        self.app.aod_controller.status_updated.connect(self._on_aod_status)
        self.app.aod_controller.position_changed.connect(self._on_position_changed)
        self.app.aod_controller.scan_completed.connect(self._on_scan_completed)
        
        # Camera signals
        self.app.camera.image_updated.connect(self._on_camera_image_updated)
        self.app.camera.camera_status_changed.connect(self._on_camera_status_changed)
        self.app.camera.camera_error.connect(self._on_camera_error)
        
        # Camera button connections
        self.camera_start_btn.clicked.connect(self._on_camera_start)
        self.camera_stop_btn.clicked.connect(self._on_camera_stop)
    
    def _initialize_ui(self):
        """Initialize UI state"""
        # Disable controls until system is ready
        self._set_ui_enabled(False)
        
        # Log initial message
        self._log_status("System initializing...")
    
    def _set_ui_enabled(self, enabled: bool):
        """Enable or disable UI controls"""
        widgets = [
            self.x_spinbox, self.y_spinbox, self.mod_spinbox,
            self.set_position_btn, self.enable_aod_btn,
            self.add_scan_position_btn, self.clear_scan_btn,
            self.start_scan_btn, self.stop_scan_btn,
            self.scan_rate_spinbox,
            self.start_rl_btn, self.stop_rl_btn, self.reset_rl_btn,
            self.load_model_btn, self.save_model_btn,
            self.load_calib_btn, self.save_calib_btn
        ]
        
        for widget in widgets:
            widget.setEnabled(enabled)
        
        # Emergency stop is always enabled
        self.emergency_stop_btn.setEnabled(True)
    
    def _log_status(self, message: str):
        """Log status message to status text area"""
        self.status_text.append(message)
        self.status_bar.showMessage(message)
    
    def _on_update_status(self, message: str):
        """Handle status updates from application"""
        self._log_status(message)
    
    def _on_aod_status(self, message: str):
        """Handle AOD status updates"""
        self.current_state_label.setText(f"Current State: {message}")
        self._log_status(f"AOD: {message}")
    
    def _on_position_changed(self, x: float, y: float):
        """Handle position change updates"""
        self._log_status(f"Position changed: x={x:.3f}, y={y:.3f}")
    
    def _on_scan_completed(self):
        """Handle scan completion"""
        self._log_status("Scan completed")
    
    def _on_camera_image_updated(self, image):
        """Handle camera image updates"""
        try:
            # Scale image to fit label while maintaining aspect ratio
            pixmap = QPixmap.fromImage(image)
            if not pixmap.isNull():
                # Scale to fit label
                scaled_pixmap = pixmap.scaled(
                    self.camera_label.size(), 
                    Qt.KeepAspectRatio, 
                    Qt.SmoothTransformation
                )
                self.camera_label.setPixmap(scaled_pixmap)
        except Exception as e:
            self.logger.error(f"Error updating camera image: {str(e)}")
    
    def _on_camera_status_changed(self, status):
        """Handle camera status changes"""
        self.camera_status_label.setText(f"Camera: {status}")
        self._log_status(f"Camera status: {status}")
    
    def _on_camera_error(self, error):
        """Handle camera errors"""
        self._log_status(f"Camera error: {error}")
        QMessageBox.warning(self, "Camera Error", error)
    
    def _on_camera_start(self):
        """Handle camera start button"""
        if not self.app.camera.is_running:
            self._log_status("Starting camera...")
            if self.app.camera.initialize(simulation=True):  # Always use simulation for now
                self.app.camera.start_acquisition()
        else:
            self._log_status("Camera already running")
    
    def _on_camera_stop(self):
        """Handle camera stop button"""
        if self.app.camera.is_running:
            self._log_status("Stopping camera...")
            self.app.camera.stop_acquisition()
        else:
            self._log_status("Camera not running")
    
    def _on_camera_simulation_changed(self, state):
        """Handle camera simulation mode checkbox"""
        simulation_mode = state == Qt.Checked
        self._log_status(f"Camera simulation mode: {'ON' if simulation_mode else 'OFF'}")
        # Note: Changing simulation mode requires restarting the camera
    
    def _on_clear_visualization(self):
        """Handle clear visualization button"""
        self._log_status("Clearing visualization data")
        self.app.visualization.clear_data()
        self.app.visualization.update_visualization()
    
    def _on_set_position(self):
        """Handle set position button click"""
        x = self.x_spinbox.value()
        y = self.y_spinbox.value()
        modulation = self.mod_spinbox.value()
        
        self._log_status(f"Setting position: x={x:.3f}, y={y:.3f}, mod={modulation:.2f}V")
        
        # Call AOD controller
        success = self.app.aod_controller.set_position(x, y, modulation)
        
        if not success:
            QMessageBox.warning(self, "Position Error", "Failed to set AOD position")
    
    def _on_enable_aod(self, enabled: bool):
        """Handle AOD enable/disable"""
        if enabled:
            self._log_status("Enabling AOD control")
            # Enable AOD
            success = self.app.aod_controller._set_enable(True)
            if not success:
                self.enable_aod_btn.setChecked(False)
                QMessageBox.warning(self, "AOD Error", "Failed to enable AOD")
        else:
            self._log_status("Disabling AOD control")
            # Disable AOD
            success = self.app.aod_controller._set_enable(False)
            if not success:
                self.enable_aod_btn.setChecked(True)
                QMessageBox.warning(self, "AOD Error", "Failed to disable AOD")
    
    def _on_emergency_stop(self):
        """Handle emergency stop"""
        reply = QMessageBox.question(
            self, "Emergency Stop", 
            "Are you sure you want to execute EMERGENCY STOP?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._log_status("EMERGENCY STOP executed")
            self.app.aod_controller.emergency_stop()
    
    def _on_add_scan_position(self):
        """Handle add scan position"""
        self._log_status("Add scan position clicked")
        # TODO: Implement scan position management
    
    def _on_clear_scan(self):
        """Handle clear scan"""
        self._log_status("Clear scan clicked")
        # TODO: Implement scan clearing
    
    def _on_start_scan(self):
        """Handle start scan"""
        self._log_status("Start scan clicked")
        # TODO: Implement scan starting
    
    def _on_stop_scan(self):
        """Handle stop scan"""
        self._log_status("Stop scan clicked")
        # TODO: Implement scan stopping
    
    def _on_start_rl(self):
        """Handle start RL training"""
        if not self.app.foraging_agent.training:
            self._log_status("Starting RL training...")
            if self.app.foraging_agent.start_training():
                self.rl_status_label.setText("RL Status: Training")
            else:
                self.rl_status_label.setText("RL Status: Error")
        else:
            self._log_status("RL training already in progress")
    
    def _on_stop_rl(self):
        """Handle stop RL training"""
        if self.app.foraging_agent.training:
            self._log_status("Stopping RL training...")
            self.app.foraging_agent.stop_training()
            self.rl_status_label.setText("RL Status: Ready")
        else:
            self._log_status("RL training not active")
    
    def _on_reset_rl(self):
        """Handle reset RL agent"""
        self._log_status("Resetting RL agent...")
        if self.app.foraging_agent.reset_agent():
            self.rl_status_label.setText("RL Status: Ready")
        else:
            self.rl_status_label.setText("RL Status: Error")
    
    def _on_load_model(self):
        """Handle load model"""
        model_name, ok = QFileDialog.getOpenFileName(
            self, "Load RL Model", "models", "Model Files (*.pth *.pt)"
        )
        if ok and model_name:
            self._log_status(f"Loading model: {model_name}")
            if self.app.foraging_agent.load_rl_model(model_name):
                self._log_status("Model loaded successfully")
            else:
                self._log_status("Failed to load model")
    
    def _on_save_model(self):
        """Handle save model"""
        model_name, ok = QFileDialog.getSaveFileName(
            self, "Save RL Model", "models/rl_model.pth", "Model Files (*.pth *.pt)"
        )
        if ok and model_name:
            self._log_status(f"Saving model: {model_name}")
            if self.app.foraging_agent.save_rl_model(model_name):
                self._log_status("Model saved successfully")
            else:
                self._log_status("Failed to save model")
    
    def _on_load_calibration(self):
        """Handle load calibration"""
        self._log_status("Load calibration clicked")
        # TODO: Implement calibration loading
    
    def _on_save_calibration(self):
        """Handle save calibration"""
        self._log_status("Save calibration clicked")
        # TODO: Implement calibration saving
    
    def closeEvent(self, event):
        """Handle window close event"""
        reply = QMessageBox.question(
            self, "Confirm Exit",
            "Are you sure you want to exit?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            event.accept()
            self._log_status("Application closing")
        else:
            event.ignore()
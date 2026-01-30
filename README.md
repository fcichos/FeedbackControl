# FeedbackControl - PyQt Optical Trapping System

A comprehensive PyQt-based control system for optical trapping with integrated reinforcement learning, replacing the original LabView implementation.

## Overview

FeedbackControl provides a modern, cross-platform interface for controlling optical trapping systems with advanced features:

- **Real-time camera monitoring**
- **AOD (Acousto-Optic Deflector) control**
- **Reinforcement Learning integration**
- **Data visualization and logging**
- **Cross-platform compatibility**

## Installation

### Prerequisites

- Python 3.7+
- pip (Python package manager)

### Install Dependencies

```bash
cd PyQt_Foraging_Control/FeedbackControl
pip install -r requirements.txt
```

### Optional Dependencies

For full hardware support on Windows:
- ADwin Gold II hardware and drivers
- Camera drivers for your specific camera model

## Usage

### Basic Usage

```bash
cd PyQt_Foraging_Control/FeedbackControl
python -m FeedbackControl
```

Or run directly:

```bash
python src/main.py
```

### Command Line Interface

```bash
# Start the application
python -m FeedbackControl

# Run with specific configuration
python src/main.py --config custom_config.json
```

## Features

### 1. Camera System

- **Real-time camera feed** with OpenCV support
- **Simulation mode** for testing without hardware
- **Persistent display** on the left side of the interface
- **Camera controls** (start/stop, simulation toggle)

### 2. AOD Control

- **Precise position control** (X/Y coordinates)
- **Modulation control** for laser intensity
- **Multi-position scanning** capabilities
- **Emergency stop** functionality
- **Cross-platform hardware abstraction**

### 3. Reinforcement Learning

- **PPO algorithm integration** from original LabView project
- **Real-time decision making** based on particle positions
- **Training control** (start/stop training)
- **Model management** (load/save trained models)
- **Performance monitoring** with reward tracking

### 4. Data Visualization

- **Particle trajectory plotting** using pyqtgraph
- **Reward history visualization**
- **Target position display**
- **Real-time updates** during operation

### 5. Data Logging

- **Comprehensive session logging**
- **JSON format** for easy analysis
- **Automatic session management**
- **Status monitoring** and error tracking

## Architecture

```
FeedbackControl/
├── src/
│   ├── main.py                    # Main application entry point
│   ├── hardware/                  # Hardware control modules
│   │   ├── adwin_interface.py     # ADwin communication layer
│   │   ├── aod_controller.py      # AOD control system
│   │   └── camera_interface.py    # Camera interface
│   ├── gui/                       # GUI components
│   │   └── main_window.py         # Main application window
│   ├── rl/                        # Reinforcement Learning
│   │   ├── foraging_agent.py      # RL agent integration
│   │   └── Forager_PPO/           # Original RL modules
│   ├── data/                      # Data management
│   │   ├── data_logger.py         # Data logging system
│   │   └── data_visualization.py  # Visualization system
│   └── utils/                     # Utilities
│       └── config_manager.py      # Configuration management
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## Platform Support

| Platform | Status | Notes |
|----------|--------|-------|
| Windows | ✅ Full | Hardware support included |
| macOS | ✅ Simulation | Runs in simulation mode |
| Linux | ✅ Simulation | Runs in simulation mode |

## Configuration

The system uses automatic configuration based on your platform:

- **Windows**: Attempts to use real ADwin hardware and cameras
- **macOS/Linux**: Runs in simulation mode with virtual hardware
- **Custom**: Modify `config.json` for advanced settings

### Configuration File

Create a `config.json` file to customize settings:

```json
{
  "system": {
    "data_logging_enabled": true,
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
  }
}
```

## Development

### Running Tests

```bash
# Run unit tests
python -m unittest discover tests/

# Run specific test
python -m unittest tests.test_hardware
```

### Code Style

```bash
# Check code style
pylint src/

# Run type checking
mypy src/
```

## Troubleshooting

### Common Issues

**Issue: Camera not detected**
- Ensure camera is properly connected
- Check camera permissions
- Try simulation mode as fallback

**Issue: ADwin hardware not found (Windows)**
- Verify ADwin drivers are installed
- Check hardware connections
- Run as administrator if needed

**Issue: Missing dependencies**
```bash
pip install -r requirements.txt
```

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to your branch
5. Open a pull request

### Code Standards

- Follow PEP 8 style guide
- Use type hints
- Write docstrings
- Include unit tests
- Update documentation

## License

This project is licensed under the MIT License.

## Contact

For questions or support, please contact:
- **Email**: support@opticalrl.org
- **Website**: https://opticalrl.org
- **GitHub**: https://github.com/opticalrl/feedbackcontrol

## Acknowledgments

- Original LabView implementation team
- PyQt and Python open-source communities
- Reinforcement Learning research community

---

**FeedbackControl © 2025 OpticalRL Team**

*Modern optical trapping control with reinforcement learning* 🚀
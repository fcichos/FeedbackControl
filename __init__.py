"""
FeedbackControl Package

Main package for the PyQt Foraging Control System with integrated feedback control.
"""

from .src.main import main

__version__ = "1.0.0"
__author__ = "OpticalRL Team"
__description__ = "PyQt-based optical trapping control system with reinforcement learning"

# Export main function for easy access
__all__ = ["main"]
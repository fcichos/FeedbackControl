"""
Setup script for FeedbackControl
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="FeedbackControl",
    version="1.0.0",
    author="OpticalRL Team",
    author_email="support@opticalrl.org",
    description="PyQt-based optical trapping control system with reinforcement learning",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/opticalrl/feedbackcontrol",
    package_dir={"": "."},
    packages=find_packages(),
    include_package_data=True,
    python_requires=">=3.7",
    install_requires=[
        "PyQt5==5.15.7",
        "numpy==1.24.3",
        "torch==2.0.1",
        "opencv-python==4.8.0.74",
        "pyqtgraph==0.13.3",
        "scipy==1.10.1",
        "pandas==2.0.3",
    ],
    entry_points={
        "console_scripts": [
            "feedbackcontrol=FeedbackControl.src.main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Topic :: Scientific/Engineering",
        "Topic :: Software Development :: User Interfaces",
    ],
)
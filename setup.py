"""
Setup script for Autonomous Vehicle System
"""

from setuptools import setup, find_packages
import os

# Read README file
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    with open(readme_path, 'r', encoding='utf-8') as f:
        return f.read()

# Read requirements
def read_requirements():
    req_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    with open(req_path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="autonomous-rally-car",
    version="1.0.0",
    description="Autonomous driving system for 1/8 scale rally car using computer vision",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    author="Autonomous Vehicle Team",
    author_email="team@autonomous-vehicle.com",
    url="https://github.com/yourusername/Autonomous-Vehicle",
    
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    
    python_requires=">=3.7",
    install_requires=read_requirements(),
    
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Intended Audience :: Science/Research", 
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Image Recognition",
    ],
    
    keywords="autonomous vehicle, computer vision, robotics, opencv, machine learning",
    
    entry_points={
        "console_scripts": [
            "autonomous-car=main_controller:main",
        ],
    },
    
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.12.0", 
            "black>=21.0.0",
            "flake8>=3.8.0",
        ],
        "analysis": [
            "matplotlib>=3.3.0",
            "pillow>=8.0.0",
        ],
    },
    
    include_package_data=True,
    package_data={
        "": ["*.md", "*.txt", "*.yml", "*.yaml"],
    },
    
    project_urls={
        "Bug Reports": "https://github.com/yourusername/Autonomous-Vehicle/issues",
        "Source": "https://github.com/yourusername/Autonomous-Vehicle",
        "Documentation": "https://github.com/yourusername/Autonomous-Vehicle/docs",
    },
)
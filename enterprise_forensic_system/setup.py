"""
Enterprise Forensic System - Setup Configuration
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    with open(requirements_file) as f:
        requirements = [
            line.strip()
            for line in f
            if line.strip() and not line.startswith("#")
        ]

setup(
    name="enterprise-forensic-system",
    version="2.0.0",
    description="Advanced forensic analysis platform for IP theft and financial fraud investigation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Brent Michael Škoda",
    author_email="bmskoda@example.com",
    url="https://github.com/bmskoda/enterprise-forensic-system",
    license="Proprietary",

    packages=find_packages(where="src"),
    package_dir={"": "src"},

    python_requires=">=3.10",
    install_requires=requirements,

    entry_points={
        "console_scripts": [
            "forensic-system=forensic_system.main:main",
        ],
    },

    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Legal Industry",
        "Topic :: Security",
        "Topic :: Office/Business :: Financial",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],

    keywords="forensics investigation fraud-detection blockchain-analysis patent-analysis",

    include_package_data=True,
    zip_safe=False,
)

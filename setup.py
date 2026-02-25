"""Setup configuration for ortho-implant-benchmarking package."""

from pathlib import Path

from setuptools import find_packages, setup

this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="ortho-implant-benchmarking",
    version="1.0.0",
    author="Paulo Nascimento",
    author_email="paulo@example.com",
    description="Cross-reference hospital orthopedic implant purchases against alternative vendor catalogs to identify cost savings",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/paulonascimento/ortho-implant-benchmarking",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Intended Audience :: Healthcare Industry",
        "Topic :: Office/Business :: Financial",
    ],
    python_requires=">=3.11",
    install_requires=[
        "pandas>=2.0.0",
        "matplotlib>=3.7.0",
        "seaborn>=0.12.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
        ],
    },
)

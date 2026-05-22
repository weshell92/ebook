"""Setup script for EPUB Reader application."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="epub-reader",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A feature-rich EPUB reader with editing capabilities",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/epub-reader",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Desktop Environment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.10",
    install_requires=[
        "PyQt6>=6.5.0",
        "PyQt6-WebEngine>=6.5.0",
        "ebooklib>=0.18",
        "beautifulsoup4>=4.12.0",
        "lxml>=4.9.0",
        "Pillow>=10.0.0",
        "chardet>=5.0.0",
        "python-slugify>=8.0.0",
    ],
    entry_points={
        "console_scripts": [
            "epub-reader=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["resources/**/*"],
    },
)

from setuptools import setup, find_packages

setup(
    name="video_frame_analyzer",
    version="0.1.0",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    install_requires=[
        "opencv-python>=4.8.0",
        "google-generativeai>=0.3.0",
        "anthropic>=0.18.0",
        "numpy>=1.24.0",
        "pillow>=10.0.0",
        "pyyaml>=6.0",
        "aiohttp>=3.8.0",
        "pytest>=7.0.0",
    ],
    entry_points={
        'console_scripts': [
            'analyze-video=main:main',
        ],
    },
)
"""Package setup for AI Web Testing Framework."""

from setuptools import setup, find_packages

with open("requirements.txt") as f:
    install_requires = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="ai-web-testing-framework",
    version="1.0.0",
    description="AI-powered web UI testing with self-healing locators and automated test generation",
    long_description=open("DOCUMENTATION.md").read(),
    long_description_content_type="text/markdown",
    author="Your Team",
    python_requires=">=3.8",
    packages=find_packages(exclude=["tests*", "examples*", "scripts*"]),
    install_requires=install_requires,
    entry_points={
        "console_scripts": [
            "aiwt=cli:cli",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Testing",
    ],
)

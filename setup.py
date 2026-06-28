"""
Setup file for Godrej Properties AI Automation
"""

from setuptools import setup, find_packages

setup(
    name="godrej-ai-agent",
    version="1.0.0",
    author="AI Automation Engineer",
    description="AI Site Performance & Cash Flow Agent for Godrej Properties",
    packages=find_packages(),
    install_requires=[
        'pandas>=2.0.0',
        'numpy>=1.24.0',
        'openpyxl>=3.1.0',
        'matplotlib>=3.7.0',
        'seaborn>=0.12.0',
        'python-dotenv>=1.0.0',
        'openai>=0.28.0',
        'langchain>=0.0.267',
        'jinja2>=3.1.0',
        'fpdf>=1.7.4',
        'markdown>=3.4.0',
        'pydantic>=2.0.0',
        'python-dateutil>=2.8.0'
    ],
    python_requires='>=3.8',
    entry_points={
        'console_scripts': [
            'godrej-agent=src.main:main',
        ],
    },
)
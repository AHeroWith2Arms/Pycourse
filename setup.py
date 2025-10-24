"""
Установочный скрипт для HeadHunter Vacancy Manager.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="headhunter-vacancy-manager",
    version="1.0.0",
    author="HeadHunter Vacancy Manager Team",
    author_email="team@example.com",
    description="Программа для сбора и анализа вакансий с сайта HeadHunter.ru",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/headhunter-vacancy-manager",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Internet :: WWW/HTTP :: Dynamic Content",
        "Topic :: Office/Business :: Human Resources",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "headhunter-manager=main:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)

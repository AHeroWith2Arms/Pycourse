"""
HeadHunter Vacancy Manager - пакет для работы с вакансиями HeadHunter.

Этот пакет предоставляет функциональность для:
- Сбора данных о компаниях и вакансиях через API HeadHunter
- Работы с базой данных PostgreSQL
- Управления и фильтрации вакансий
- Интерактивного пользовательского интерфейса
"""

__version__ = "1.0.0"
__author__ = "HeadHunter Vacancy Manager Team"
__email__ = "team@example.com"

from .api_client import HeadHunterAPI
from .file_manager import FileManager
from .vacancy_manager import VacancyManager, Vacancy
from .database_manager import DatabaseManager

__all__ = [
    "HeadHunterAPI",
    "FileManager", 
    "VacancyManager",
    "Vacancy",
    "DatabaseManager"
]

"""
Модуль для взаимодействия с вакансиями.
Содержит класс для обработки и фильтрации вакансий.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Vacancy:
    """Класс для представления вакансии."""
    
    id: str
    name: str
    salary_from: Optional[int]
    salary_to: Optional[int]
    salary_currency: str
    avg_salary: Optional[float]
    area: str
    published_at: str
    url: str
    company_id: int
    company_name: str = ""
    
    def __str__(self) -> str:
        """Строковое представление вакансии."""
        salary_info = "Не указана"
        if self.avg_salary:
            salary_info = f"{self.avg_salary:,.0f} {self.salary_currency}"
        elif self.salary_from or self.salary_to:
            if self.salary_from and self.salary_to:
                salary_info = f"{self.salary_from:,} - {self.salary_to:,} {self.salary_currency}"
            elif self.salary_from:
                salary_info = f"от {self.salary_from:,} {self.salary_currency}"
            elif self.salary_to:
                salary_info = f"до {self.salary_to:,} {self.salary_currency}"
        
        return f"""
Вакансия: {self.name}
Компания: {self.company_name}
Зарплата: {salary_info}
Город: {self.area}
Ссылка: {self.url}
"""


class VacancyManager:
    """Класс для управления вакансиями."""
    
    def __init__(self):
        """Инициализация менеджера вакансий."""
        self.vacancies: List[Vacancy] = []
    
    def add_vacancy(self, vacancy_data: Dict) -> None:
        """
        Добавляет вакансию в список.
        
        Args:
            vacancy_data: Словарь с данными вакансии
        """
        vacancy = Vacancy(
            id=vacancy_data.get('id', ''),
            name=vacancy_data.get('name', ''),
            salary_from=vacancy_data.get('salary_from'),
            salary_to=vacancy_data.get('salary_to'),
            salary_currency=vacancy_data.get('salary_currency', 'RUR'),
            avg_salary=vacancy_data.get('avg_salary'),
            area=vacancy_data.get('area', ''),
            published_at=vacancy_data.get('published_at', ''),
            url=vacancy_data.get('url', ''),
            company_id=vacancy_data.get('company_id', 0),
            company_name=vacancy_data.get('company_name', '')
        )
        self.vacancies.append(vacancy)
    
    def filter_by_salary(self, min_salary: float) -> List[Vacancy]:
        """
        Фильтрует вакансии по минимальной зарплате.
        
        Args:
            min_salary: Минимальная зарплата
            
        Returns:
            Список отфильтрованных вакансий
        """
        return [v for v in self.vacancies if v.avg_salary and v.avg_salary >= min_salary]
    
    def filter_by_keywords(self, keywords: List[str]) -> List[Vacancy]:
        """
        Фильтрует вакансии по ключевым словам в названии.
        
        Args:
            keywords: Список ключевых слов
            
        Returns:
            Список отфильтрованных вакансий
        """
        filtered = []
        for vacancy in self.vacancies:
            name_lower = vacancy.name.lower()
            if any(keyword.lower() in name_lower for keyword in keywords):
                filtered.append(vacancy)
        return filtered
    
    def get_average_salary(self) -> float:
        """
        Вычисляет среднюю зарплату по всем вакансиям.
        
        Returns:
            Средняя зарплата
        """
        salaries = [v.avg_salary for v in self.vacancies if v.avg_salary]
        return sum(salaries) / len(salaries) if salaries else 0
    
    def get_vacancies_above_average(self) -> List[Vacancy]:
        """
        Возвращает вакансии с зарплатой выше средней.
        
        Returns:
            Список вакансий с зарплатой выше средней
        """
        avg_salary = self.get_average_salary()
        return self.filter_by_salary(avg_salary)
    
    def get_vacancies_by_company(self, company_id: int) -> List[Vacancy]:
        """
        Возвращает вакансии конкретной компании.
        
        Args:
            company_id: ID компании
            
        Returns:
            Список вакансий компании
        """
        return [v for v in self.vacancies if v.company_id == company_id]
    
    def get_all_vacancies(self) -> List[Vacancy]:
        """
        Возвращает все вакансии.
        
        Returns:
            Список всех вакансий
        """
        return self.vacancies
    
    def clear_vacancies(self) -> None:
        """Очищает список вакансий."""
        self.vacancies.clear()

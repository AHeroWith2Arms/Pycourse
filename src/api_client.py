"""
Модуль для взаимодействия с API HeadHunter.
Содержит класс для получения данных о компаниях и вакансиях.
"""

import requests
from typing import Dict, List, Optional
import time


class HeadHunterAPI:
    """Класс для работы с API HeadHunter."""
    
    def __init__(self):
        """Инициализация API клиента."""
        self.base_url = "https://api.hh.ru"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_companies(self, company_ids: List[int]) -> List[Dict]:
        """
        Получает информацию о компаниях по их ID.
        
        Args:
            company_ids: Список ID компаний
            
        Returns:
            Список словарей с информацией о компаниях
        """
        companies = []
        
        for company_id in company_ids:
            try:
                url = f"{self.base_url}/employers/{company_id}"
                response = self.session.get(url)
                response.raise_for_status()
                
                company_data = response.json()
                companies.append({
                    'id': company_data.get('id'),
                    'name': company_data.get('name'),
                    'description': company_data.get('description', ''),
                    'area': company_data.get('area', {}).get('name', ''),
                    'site_url': company_data.get('site_url', ''),
                    'alternate_url': company_data.get('alternate_url', '')
                })
                
                # Задержка между запросами
                time.sleep(0.25)
                
            except requests.RequestException as e:
                print(f"Ошибка при получении данных о компании {company_id}: {e}")
                continue
                
        return companies
    
    def get_vacancies(self, company_id: int, per_page: int = 100) -> List[Dict]:
        """
        Получает вакансии компании.
        
        Args:
            company_id: ID компании
            per_page: Количество вакансий на страницу
            
        Returns:
            Список словарей с информацией о вакансиях
        """
        vacancies = []
        page = 0
        
        while True:
            try:
                url = f"{self.base_url}/vacancies"
                params = {
                    'employer_id': company_id,
                    'per_page': per_page,
                    'page': page,
                    'only_with_salary': True
                }
                
                response = self.session.get(url, params=params)
                response.raise_for_status()
                
                data = response.json()
                items = data.get('items', [])
                
                if not items:
                    break
                
                for item in items:
                    salary = item.get('salary', {})
                    salary_from = salary.get('from')
                    salary_to = salary.get('to')
                    salary_currency = salary.get('currency', 'RUR')
                    
                    # Вычисляем среднюю зарплату
                    if salary_from and salary_to:
                        avg_salary = (salary_from + salary_to) / 2
                    elif salary_from:
                        avg_salary = salary_from
                    elif salary_to:
                        avg_salary = salary_to
                    else:
                        avg_salary = None
                    
                    vacancies.append({
                        'id': item.get('id'),
                        'name': item.get('name'),
                        'salary_from': salary_from,
                        'salary_to': salary_to,
                        'salary_currency': salary_currency,
                        'avg_salary': avg_salary,
                        'area': item.get('area', {}).get('name', ''),
                        'published_at': item.get('published_at'),
                        'url': item.get('alternate_url'),
                        'company_id': company_id
                    })
                
                page += 1
                time.sleep(0.25)
                
            except requests.RequestException as e:
                print(f"Ошибка при получении вакансий компании {company_id}: {e}")
                break
                
        return vacancies

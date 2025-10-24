"""
Тесты для модуля api_client.
"""

import unittest
from unittest.mock import patch, Mock
import sys
import os

# Добавляем src в путь для импорта
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from api_client import HeadHunterAPI


class TestHeadHunterAPI(unittest.TestCase):
    """Тесты для класса HeadHunterAPI."""
    
    def setUp(self):
        """Настройка перед каждым тестом."""
        self.api = HeadHunterAPI()
    
    def test_init(self):
        """Тест инициализации API клиента."""
        self.assertEqual(self.api.base_url, "https://api.hh.ru")
        self.assertIsNotNone(self.api.session)
        self.assertIn('User-Agent', self.api.session.headers)
    
    @patch('src.api_client.requests.Session.get')
    def test_get_companies_success(self, mock_get):
        """Тест успешного получения данных о компаниях."""
        # Настройка мока
        mock_response = Mock()
        mock_response.json.return_value = {
            'id': 1740,
            'name': 'Яндекс',
            'description': 'Технологическая компания',
            'area': {'name': 'Москва'},
            'site_url': 'https://yandex.ru',
            'alternate_url': 'https://hh.ru/employer/1740'
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Выполнение теста
        companies = self.api.get_companies([1740])
        
        # Проверки
        self.assertEqual(len(companies), 1)
        self.assertEqual(companies[0]['id'], 1740)
        self.assertEqual(companies[0]['name'], 'Яндекс')
    
    @patch('src.api_client.requests.Session.get')
    def test_get_companies_error(self, mock_get):
        """Тест обработки ошибки при получении данных о компаниях."""
        # Настройка мока для ошибки
        mock_get.side_effect = Exception("Network error")
        
        # Выполнение теста
        companies = self.api.get_companies([1740])
        
        # Проверки
        self.assertEqual(len(companies), 0)
    
    @patch('src.api_client.requests.Session.get')
    def test_get_vacancies_success(self, mock_get):
        """Тест успешного получения вакансий."""
        # Настройка мока
        mock_response = Mock()
        mock_response.json.return_value = {
            'items': [{
                'id': '123456',
                'name': 'Python Developer',
                'salary': {
                    'from': 100000,
                    'to': 150000,
                    'currency': 'RUR'
                },
                'area': {'name': 'Москва'},
                'published_at': '2023-01-01T00:00:00+0300',
                'alternate_url': 'https://hh.ru/vacancy/123456'
            }]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Выполнение теста
        vacancies = self.api.get_vacancies(1740)
        
        # Проверки
        self.assertEqual(len(vacancies), 1)
        self.assertEqual(vacancies[0]['id'], '123456')
        self.assertEqual(vacancies[0]['name'], 'Python Developer')
        self.assertEqual(vacancies[0]['avg_salary'], 125000)


if __name__ == '__main__':
    unittest.main()

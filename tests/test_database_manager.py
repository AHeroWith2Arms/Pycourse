"""
Тесты для модуля database_manager.
"""

import unittest
from unittest.mock import patch, Mock, MagicMock
import sys
import os

# Добавляем src в путь для импорта
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from database_manager import DatabaseManager


class TestDatabaseManager(unittest.TestCase):
    """Тесты для класса DatabaseManager."""
    
    def setUp(self):
        """Настройка перед каждым тестом."""
        self.db_manager = DatabaseManager(
            host="localhost",
            port=5432,
            database="test_db",
            user="test_user",
            password="test_password"
        )
    
    def test_init(self):
        """Тест инициализации менеджера БД."""
        self.assertEqual(self.db_manager.host, "localhost")
        self.assertEqual(self.db_manager.port, 5432)
        self.assertEqual(self.db_manager.database, "test_db")
        self.assertEqual(self.db_manager.user, "test_user")
        self.assertEqual(self.db_manager.password, "test_password")
    
    @patch('src.database_manager.psycopg2.connect')
    def test_create_database_new(self, mock_connect):
        """Тест создания новой базы данных."""
        # Настройка мока
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.fetchone.return_value = None  # База данных не существует
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        # Выполнение теста
        self.db_manager.create_database()
        
        # Проверки
        mock_cursor.execute.assert_called_with(f"CREATE DATABASE {self.db_manager.database}")
        mock_conn.commit.assert_not_called()  # autocommit = True
    
    @patch('src.database_manager.psycopg2.connect')
    def test_create_database_exists(self, mock_connect):
        """Тест создания базы данных, которая уже существует."""
        # Настройка мока
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.fetchone.return_value = (1,)  # База данных существует
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        # Выполнение теста
        self.db_manager.create_database()
        
        # Проверки
        mock_cursor.execute.assert_called_once()
        # CREATE DATABASE не должен вызываться
        create_calls = [call for call in mock_cursor.execute.call_args_list 
                       if f"CREATE DATABASE {self.db_manager.database}" in str(call)]
        self.assertEqual(len(create_calls), 0)
    
    @patch('src.database_manager.psycopg2.connect')
    def test_get_connection_context_manager(self, mock_connect):
        """Тест контекстного менеджера подключения."""
        # Настройка мока
        mock_conn = Mock()
        mock_connect.return_value = mock_conn
        
        # Выполнение теста
        with self.db_manager.get_connection() as conn:
            self.assertEqual(conn, mock_conn)
        
        # Проверки
        mock_connect.assert_called_once_with(
            host=self.db_manager.host,
            port=self.db_manager.port,
            database=self.db_manager.database,
            user=self.db_manager.user,
            password=self.db_manager.password
        )
        mock_conn.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()

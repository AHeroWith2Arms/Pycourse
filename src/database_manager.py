"""
Модуль для работы с базой данных PostgreSQL.
Содержит классы для создания БД, таблиц и управления данными.
"""

import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Any, Optional
from contextlib import contextmanager


class DatabaseManager:
    """Класс для управления базой данных."""
    
    def __init__(self, host: str, port: int, database: str, user: str, password: str):
        """
        Инициализация менеджера базы данных.
        
        Args:
            host: Хост базы данных
            port: Порт базы данных
            database: Имя базы данных
            user: Имя пользователя
            password: Пароль
        """
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self._connection = None
    
    @contextmanager
    def get_connection(self):
        """
        Контекстный менеджер для работы с подключением к БД.
        
        Yields:
            Подключение к базе данных
        """
        try:
            self._connection = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
            yield self._connection
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            raise
        finally:
            if self._connection:
                self._connection.close()
    
    def create_database(self) -> None:
        """Создает базу данных если она не существует."""
        try:
            # Подключаемся к системной базе данных для создания новой БД
            conn = psycopg2.connect(
                host=self.host,
                port=self.port,
                database='postgres',
                user=self.user,
                password=self.password
            )
            conn.autocommit = True
            cursor = conn.cursor()
            
            # Проверяем существование базы данных
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (self.database,)
            )
            
            if not cursor.fetchone():
                cursor.execute(f"CREATE DATABASE {self.database}")
                print(f"База данных {self.database} создана")
            else:
                print(f"База данных {self.database} уже существует")
                
            cursor.close()
            conn.close()
            
        except psycopg2.Error as e:
            print(f"Ошибка при создании базы данных: {e}")
            raise
    
    def create_tables(self) -> None:
        """Создает таблицы в базе данных."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            try:
                # Создаем таблицу компаний
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS companies (
                        id INTEGER PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        description TEXT,
                        area VARCHAR(100),
                        site_url VARCHAR(255),
                        alternate_url VARCHAR(255)
                    )
                """)
                
                # Создаем таблицу вакансий
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS vacancies (
                        id VARCHAR(20) PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        salary_from INTEGER,
                        salary_to INTEGER,
                        salary_currency VARCHAR(10),
                        avg_salary DECIMAL(10,2),
                        area VARCHAR(100),
                        published_at TIMESTAMP,
                        url VARCHAR(255),
                        company_id INTEGER REFERENCES companies(id)
                    )
                """)
                
                conn.commit()
                print("Таблицы созданы успешно")
                
            except psycopg2.Error as e:
                conn.rollback()
                print(f"Ошибка при создании таблиц: {e}")
                raise
            finally:
                cursor.close()
    
    def insert_company(self, company_data: Dict[str, Any]) -> None:
        """
        Вставляет данные компании в таблицу.
        
        Args:
            company_data: Словарь с данными компании
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    INSERT INTO companies (id, name, description, area, site_url, alternate_url)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        name = EXCLUDED.name,
                        description = EXCLUDED.description,
                        area = EXCLUDED.area,
                        site_url = EXCLUDED.site_url,
                        alternate_url = EXCLUDED.alternate_url
                """, (
                    company_data['id'],
                    company_data['name'],
                    company_data['description'],
                    company_data['area'],
                    company_data['site_url'],
                    company_data['alternate_url']
                ))
                
                conn.commit()
                
            except psycopg2.Error as e:
                conn.rollback()
                print(f"Ошибка при вставке компании {company_data.get('name', 'Unknown')}: {e}")
                raise
            finally:
                cursor.close()
    
    def insert_vacancy(self, vacancy_data: Dict[str, Any]) -> None:
        """
        Вставляет данные вакансии в таблицу.
        
        Args:
            vacancy_data: Словарь с данными вакансии
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    INSERT INTO vacancies (id, name, salary_from, salary_to, salary_currency, 
                                        avg_salary, area, published_at, url, company_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        name = EXCLUDED.name,
                        salary_from = EXCLUDED.salary_from,
                        salary_to = EXCLUDED.salary_to,
                        salary_currency = EXCLUDED.salary_currency,
                        avg_salary = EXCLUDED.avg_salary,
                        area = EXCLUDED.area,
                        published_at = EXCLUDED.published_at,
                        url = EXCLUDED.url,
                        company_id = EXCLUDED.company_id
                """, (
                    vacancy_data['id'],
                    vacancy_data['name'],
                    vacancy_data['salary_from'],
                    vacancy_data['salary_to'],
                    vacancy_data['salary_currency'],
                    vacancy_data['avg_salary'],
                    vacancy_data['area'],
                    vacancy_data['published_at'],
                    vacancy_data['url'],
                    vacancy_data['company_id']
                ))
                
                conn.commit()
                
            except psycopg2.Error as e:
                conn.rollback()
                print(f"Ошибка при вставке вакансии {vacancy_data.get('name', 'Unknown')}: {e}")
                raise
            finally:
                cursor.close()
    
    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """
        Получает список всех компаний и количества вакансий у каждой компании.
        
        Returns:
            Список словарей с информацией о компаниях и количестве вакансий
        """
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            try:
                cursor.execute("""
                    SELECT c.name, COUNT(v.id) as vacancies_count
                    FROM companies c
                    LEFT JOIN vacancies v ON c.id = v.company_id
                    GROUP BY c.id, c.name
                    ORDER BY vacancies_count DESC
                """)
                
                return cursor.fetchall()
                
            except psycopg2.Error as e:
                print(f"Ошибка при получении списка компаний: {e}")
                return []
            finally:
                cursor.close()
    
    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        """
        Получает список всех вакансий с указанием названия компании.
        
        Returns:
            Список словарей с информацией о вакансиях
        """
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            try:
                cursor.execute("""
                    SELECT v.name, c.name as company_name, v.salary_from, v.salary_to, v.url
                    FROM vacancies v
                    JOIN companies c ON v.company_id = c.id
                    ORDER BY v.avg_salary DESC NULLS LAST
                """)
                
                return cursor.fetchall()
                
            except psycopg2.Error as e:
                print(f"Ошибка при получении списка вакансий: {e}")
                return []
            finally:
                cursor.close()
    
    def get_avg_salary(self) -> float:
        """
        Получает среднюю зарплату по всем вакансиям.
        
        Returns:
            Средняя зарплата
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    SELECT AVG(avg_salary) as avg_salary
                    FROM vacancies
                    WHERE avg_salary IS NOT NULL
                """)
                
                result = cursor.fetchone()
                return float(result[0]) if result[0] else 0
                
            except psycopg2.Error as e:
                print(f"Ошибка при получении средней зарплаты: {e}")
                return 0
            finally:
                cursor.close()
    
    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """
        Получает список вакансий с зарплатой выше средней.
        
        Returns:
            Список словарей с информацией о вакансиях
        """
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            try:
                cursor.execute("""
                    SELECT v.name, c.name as company_name, v.salary_from, v.salary_to, v.url
                    FROM vacancies v
                    JOIN companies c ON v.company_id = c.id
                    WHERE v.avg_salary > (
                        SELECT AVG(avg_salary)
                        FROM vacancies
                        WHERE avg_salary IS NOT NULL
                    )
                    ORDER BY v.avg_salary DESC
                """)
                
                return cursor.fetchall()
                
            except psycopg2.Error as e:
                print(f"Ошибка при получении вакансий с высокой зарплатой: {e}")
                return []
            finally:
                cursor.close()
    
    def get_vacancies_by_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Получает список вакансий по ключевому слову в названии.
        
        Args:
            keyword: Ключевое слово для поиска
            
        Returns:
            Список словарей с информацией о вакансиях
        """
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            try:
                cursor.execute("""
                    SELECT v.name, c.name as company_name, v.salary_from, v.salary_to, v.url
                    FROM vacancies v
                    JOIN companies c ON v.company_id = c.id
                    WHERE LOWER(v.name) LIKE LOWER(%s)
                    ORDER BY v.avg_salary DESC NULLS LAST
                """, (f'%{keyword}%',))
                
                return cursor.fetchall()
                
            except psycopg2.Error as e:
                print(f"Ошибка при поиске вакансий по ключевому слову: {e}")
                return []
            finally:
                cursor.close()

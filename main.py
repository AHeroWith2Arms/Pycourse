"""
Основной скрипт программы для работы с вакансиями HeadHunter.
Собирает данные о компаниях и вакансиях, сохраняет в БД и предоставляет интерфейс для работы с данными.
"""

from src.api_client import HeadHunterAPI
from src.file_manager import FileManager
from src.vacancy_manager import VacancyManager
from src.database_manager import DatabaseManager
import sys


def main():
    """Основная функция программы."""
    print("=== Программа для работы с вакансиями HeadHunter ===\n")
    
    # Инициализация менеджеров
    file_manager = FileManager()
    api_client = HeadHunterAPI()
    vacancy_manager = VacancyManager()
    
    # Получение конфигурации
    db_config = file_manager.get_database_config()
    company_ids = file_manager.get_company_ids()
    
    # Инициализация менеджера БД
    db_manager = DatabaseManager(
        host=db_config['host'],
        port=db_config['port'],
        database=db_config['database'],
        user=db_config['user'],
        password=db_config['password']
    )
    
    try:
        # Создание БД и таблиц
        print("1. Создание базы данных и таблиц...")
        db_manager.create_database()
        db_manager.create_tables()
        print("✓ База данных и таблицы готовы\n")
        
        # Сбор данных о компаниях
        print("2. Сбор данных о компаниях...")
        companies = api_client.get_companies(company_ids)
        print(f"✓ Получено данных о {len(companies)} компаниях\n")
        
        # Сохранение компаний в БД
        print("3. Сохранение компаний в базу данных...")
        for company in companies:
            db_manager.insert_company(company)
        print("✓ Компании сохранены в базу данных\n")
        
        # Сбор вакансий
        print("4. Сбор вакансий...")
        all_vacancies = []
        for company in companies:
            print(f"   Сбор вакансий для {company['name']}...")
            vacancies = api_client.get_vacancies(company['id'])
            all_vacancies.extend(vacancies)
            print(f"   Найдено {len(vacancies)} вакансий")
        
        print(f"✓ Всего собрано {len(all_vacancies)} вакансий\n")
        
        # Сохранение вакансий в БД
        print("5. Сохранение вакансий в базу данных...")
        for vacancy in all_vacancies:
            db_manager.insert_vacancy(vacancy)
        print("✓ Вакансии сохранены в базу данных\n")
        
        # Запуск интерфейса пользователя
        user_interface(db_manager)
        
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)


def user_interface(db_manager: DatabaseManager) -> None:
    """
    Интерфейс взаимодействия с пользователем.
    
    Args:
        db_manager: Менеджер базы данных
    """
    while True:
        print("\n" + "="*50)
        print("МЕНЮ УПРАВЛЕНИЯ ВАКАНСИЯМИ")
        print("="*50)
        print("1. Получить список всех компаний и количество вакансий")
        print("2. Получить список всех вакансий")
        print("3. Получить среднюю зарплату по вакансиям")
        print("4. Получить список вакансий с зарплатой выше средней")
        print("5. Найти вакансии по ключевому слову")
        print("0. Выход")
        print("="*50)
        
        choice = input("Выберите пункт меню (0-5): ").strip()
        
        if choice == "0":
            print("До свидания!")
            break
        elif choice == "1":
            show_companies_and_vacancies_count(db_manager)
        elif choice == "2":
            show_all_vacancies(db_manager)
        elif choice == "3":
            show_average_salary(db_manager)
        elif choice == "4":
            show_vacancies_with_higher_salary(db_manager)
        elif choice == "5":
            search_vacancies_by_keyword(db_manager)
        else:
            print("Неверный выбор. Попробуйте снова.")


def show_companies_and_vacancies_count(db_manager: DatabaseManager) -> None:
    """Показывает список компаний и количество вакансий."""
    print("\n--- Список компаний и количество вакансий ---")
    companies = db_manager.get_companies_and_vacancies_count()
    
    if not companies:
        print("Данные не найдены.")
        return
    
    for company in companies:
        print(f"Компания: {company['name']}")
        print(f"Количество вакансий: {company['vacancies_count']}")
        print("-" * 40)


def show_all_vacancies(db_manager: DatabaseManager) -> None:
    """Показывает список всех вакансий."""
    print("\n--- Список всех вакансий ---")
    vacancies = db_manager.get_all_vacancies()
    
    if not vacancies:
        print("Вакансии не найдены.")
        return
    
    for vacancy in vacancies:
        salary_info = "Не указана"
        if vacancy['salary_from'] and vacancy['salary_to']:
            salary_info = f"{vacancy['salary_from']:,} - {vacancy['salary_to']:,}"
        elif vacancy['salary_from']:
            salary_info = f"от {vacancy['salary_from']:,}"
        elif vacancy['salary_to']:
            salary_info = f"до {vacancy['salary_to']:,}"
        
        print(f"Вакансия: {vacancy['name']}")
        print(f"Компания: {vacancy['company_name']}")
        print(f"Зарплата: {salary_info}")
        print(f"Ссылка: {vacancy['url']}")
        print("-" * 40)


def show_average_salary(db_manager: DatabaseManager) -> None:
    """Показывает среднюю зарплату по вакансиям."""
    print("\n--- Средняя зарплата по вакансиям ---")
    avg_salary = db_manager.get_avg_salary()
    
    if avg_salary > 0:
        print(f"Средняя зарплата: {avg_salary:,.2f} руб.")
    else:
        print("Данные о зарплатах не найдены.")


def show_vacancies_with_higher_salary(db_manager: DatabaseManager) -> None:
    """Показывает вакансии с зарплатой выше средней."""
    print("\n--- Вакансии с зарплатой выше средней ---")
    vacancies = db_manager.get_vacancies_with_higher_salary()
    
    if not vacancies:
        print("Вакансии не найдены.")
        return
    
    for vacancy in vacancies:
        salary_info = "Не указана"
        if vacancy['salary_from'] and vacancy['salary_to']:
            salary_info = f"{vacancy['salary_from']:,} - {vacancy['salary_to']:,}"
        elif vacancy['salary_from']:
            salary_info = f"от {vacancy['salary_from']:,}"
        elif vacancy['salary_to']:
            salary_info = f"до {vacancy['salary_to']:,}"
        
        print(f"Вакансия: {vacancy['name']}")
        print(f"Компания: {vacancy['company_name']}")
        print(f"Зарплата: {salary_info}")
        print(f"Ссылка: {vacancy['url']}")
        print("-" * 40)


def search_vacancies_by_keyword(db_manager: DatabaseManager) -> None:
    """Поиск вакансий по ключевому слову."""
    keyword = input("\nВведите ключевое слово для поиска: ").strip()
    
    if not keyword:
        print("Ключевое слово не может быть пустым.")
        return
    
    print(f"\n--- Результаты поиска по слову '{keyword}' ---")
    vacancies = db_manager.get_vacancies_by_keyword(keyword)
    
    if not vacancies:
        print("Вакансии не найдены.")
        return
    
    for vacancy in vacancies:
        salary_info = "Не указана"
        if vacancy['salary_from'] and vacancy['salary_to']:
            salary_info = f"{vacancy['salary_from']:,} - {vacancy['salary_to']:,}"
        elif vacancy['salary_from']:
            salary_info = f"от {vacancy['salary_from']:,}"
        elif vacancy['salary_to']:
            salary_info = f"до {vacancy['salary_to']:,}"
        
        print(f"Вакансия: {vacancy['name']}")
        print(f"Компания: {vacancy['company_name']}")
        print(f"Зарплата: {salary_info}")
        print(f"Ссылка: {vacancy['url']}")
        print("-" * 40)


if __name__ == "__main__":
    main()
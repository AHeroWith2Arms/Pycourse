"""
Модуль для взаимодействия с файлами.
Содержит класс для работы с конфигурационными файлами и данными.
"""

import json
import os
from typing import Dict, List, Any


class FileManager:
    """Класс для работы с файлами."""
    
    def __init__(self, config_file: str = "config.json"):
        """
        Инициализация менеджера файлов.
        
        Args:
            config_file: Путь к файлу конфигурации
        """
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """
        Загружает конфигурацию из файла.
        
        Returns:
            Словарь с конфигурацией
        """
        default_config = {
            "database": {
                "host": "localhost",
                "port": 5432,
                "database": "headhunter",
                "user": "postgres",
                "password": "password"
            },
            "companies": [
                1740,  # Яндекс
                3529,  # Сбер
                78638, # Тинькофф
                15478, # VK
                84585, # Авито
                2180,  # Ozon
                1122462, # 1С
                1455,  # Х5
                2748,  # Роснефть
                87021  # МТС
            ]
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Ошибка при загрузке конфигурации: {e}")
                print("Используется конфигурация по умолчанию")
                return default_config
        else:
            # Создаем файл конфигурации с настройками по умолчанию
            self.save_config(default_config)
            return default_config
    
    def save_config(self, config: Dict[str, Any]) -> None:
        """
        Сохраняет конфигурацию в файл.
        
        Args:
            config: Словарь с конфигурацией
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"Ошибка при сохранении конфигурации: {e}")
    
    def get_database_config(self) -> Dict[str, Any]:
        """
        Возвращает конфигурацию базы данных.
        
        Returns:
            Словарь с настройками базы данных
        """
        return self.config.get("database", {})
    
    def get_company_ids(self) -> List[int]:
        """
        Возвращает список ID компаний для сбора вакансий.
        
        Returns:
            Список ID компаний
        """
        return self.config.get("companies", [])
    
    def save_data_to_file(self, data: List[Dict], filename: str) -> None:
        """
        Сохраняет данные в JSON файл.
        
        Args:
            data: Данные для сохранения
            filename: Имя файла
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"Данные сохранены в файл {filename}")
        except IOError as e:
            print(f"Ошибка при сохранении данных в файл {filename}: {e}")
    
    def load_data_from_file(self, filename: str) -> List[Dict]:
        """
        Загружает данные из JSON файла.
        
        Args:
            filename: Имя файла
            
        Returns:
            Список данных из файла
        """
        if not os.path.exists(filename):
            return []
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Ошибка при загрузке данных из файла {filename}: {e}")
            return []

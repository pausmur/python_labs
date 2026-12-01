from src.lab8.models import student_to_dict, student_from_dict
from pathlib import Path
import json

def students_to_json(students, path):
    data = [student_to_dict(student) for student in students]
    if Path(path).suffix.lower() != '.json': raise ValueError(f'Необходим файл в формате .json: {path}')
    with open(path, 'w', encoding = 'utf-8') as f:
        json.dump(data, f, ensure_ascii= False, indent = 2)

def students_from_json(path: str):
    json_path = Path(path)
    if not json_path.exists():
        raise FileNotFoundError(f'Файл не был найден: {json_path}')
    if json_path.suffix.lower() != '.json':
        raise ValueError(f'Необходим файл в формате .json: {json_path}')

    with json_path.open('r', encoding = 'utf-8') as json_file:
        try: data = json.load(json_file)
        except json.JSONDecodeError as e: raise ValueError(f'Ошибка в json файле: {e.lineno}, {e.msg}')
        if not isinstance(data, list): raise ValueError('Неверный формат файла')
        if not data: raise ValueError('json файл пустой')
        if not all(isinstance(item, dict) for item in data): raise ValueError('Какой-то элемент списка не является словарем')

    students = []
    for i, item in enumerate(data, 1):
        try: students.append(student_from_dict(item))
        except ValueError as e: raise ValueError(f'Ошибка в записи №{i}: {e}')
    return students

if __name__ == '__main__':
    students_from_json_example = students_from_json('data/lab08/students_input.json')
    students_to_json_example = students_to_json(students_from_json_example, 'data/lab08/students_output.json')
    print('Пример запуска битого файла:')
    try:
        students_from_json_bad = students_from_json('data/lab08/students_bad.json')
    except ValueError as e:
        print(e)


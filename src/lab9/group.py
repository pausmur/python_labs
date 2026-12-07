import csv
from pathlib import Path
from src.lab8.models import STUDENT_FIELDS, student_from_dict, validate_student
from src.lib.io_helpers import write_csv

def ensure_storage(path):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents = True, exist_ok = True)
        path.write_text(','.join(STUDENT_FIELDS), encoding="utf-8")

def load_students(path):
    ensure_storage(path)
    with open(path, encoding = 'utf-8', newline = '') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None: raise ValueError(f'В файле {path} отсутствуют заголовки')
        if tuple(reader.fieldnames) != STUDENT_FIELDS: raise ValueError(f'Неверное название/отсутствие ключа в {path}')
        rows = []
        for number, row in enumerate(reader, start = 2):
            if None in row: raise ValueError(f'В файле {path} в строке №{number} больше значений, чем нужно')
            try:
                rows.append(student_from_dict(row))
            except (ValueError, TypeError) as e:
                raise ValueError(f'В файле {path} в строке №{number} ошибка: {e}') from e
    return rows

def save_students(path, students):
    with open(Path(path), 'w', encoding = 'utf-8', newline = '') as f:
        writer = csv.DictWriter(f, fieldnames = STUDENT_FIELDS, extrasaction = 'ignore')
        writer.writeheader()
        for student in students: validate_student(student)
        writer.writerows(students)

def list_students(path, sort_by=None):
    if sort_by not in (None, 'fio', 'gpa'): raise ValueError(f'Неправильный вид сортировки sort_by: {sort_by}')
    students = load_students(path)
    if sort_by is None: return students
    return sorted(students, key = lambda x: x[sort_by])

def add_student(path, student):
    validate_student(student)
    students = load_students(path)
    students.append(dict(student))
    save_students(path, students)

def find_students(path, substr):
    substr = substr.lower()
    rows = load_students(path)
    return [r for r in rows if substr in r["fio"].lower()]

def remove_student(path, fio):
    rows = load_students(path)
    rows_update = [r for r in rows if r['fio'] != fio]
    cnt = len(rows) - len(rows_update)
    if cnt > 0: save_students(path, rows_update)
    return cnt

def update_student(path, fio, **fields):
    for key in fields:
        if key not in STUDENT_FIELDS: raise ValueError(f'{key} не совпадает с необходимыми полями')
    students = load_students(path)
    for number, student in enumerate(students):
        if student['fio'] == fio:
            updated_student = dict(student)
            updated_student.update(fields)
            validate_student(updated_student)
            students[number] = updated_student
            save_students(path, students)
            return True
    return False

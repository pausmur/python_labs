# Лабораторная №9 - «База данных» на CSV: CRUD-функции над students.csv и CLI
## Задание 1 - реализация функций хранилища и CRUD (create, read, update, delete)
### Служебные функции:
#### ensure_storage(path) — если файла нет, создать его с одной строкой-заголовком fio,birthdate,group,gpa; создать недостающие каталоги
```python
def ensure_storage(path):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents = True, exist_ok = True)
        path.write_text(','.join(STUDENT_FIELDS), encoding="utf-8")
```
#### load_students(path) -> list[dict] — csv.DictReader, каждая строка через student_from_dict; отсутствие заголовка или лишние колонки — ValueError
```python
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
```
#### save_students(path, students) — csv.DictWriter с fieldnames=STUDENT_FIELDS, newline="", encoding="utf-8"
```python
def save_students(path, students):
    with open(Path(path), 'w', encoding = 'utf-8', newline = '') as f:
        writer = csv.DictWriter(f, fieldnames = STUDENT_FIELDS, extrasaction = 'ignore')
        writer.writeheader()
        for student in students: validate_student(student)
        writer.writerows(students)
```
### CRUD:
#### add_student(path, student) — валидирует запись, дописывает в конец; вернуть ничего не нужно
```python
def add_student(path, student):
    validate_student(student)
    students = load_students(path)
    students.append(dict(student))
    save_students(path, students)
```
#### list_students(path, sort_by=None) — sort_by ∈ {None, "fio", "gpa"}; сортировать через sorted(..., key=...); неизвестное значение — ValueError
```python
def list_students(path, sort_by=None):
    if sort_by not in (None, 'fio', 'gpa'): raise ValueError(f'Неправильный вид сортировки sort_by: {sort_by}')
    students = load_students(path)
    if sort_by is None: return students
    return sorted(students, key = lambda x: x[sort_by])
```
#### find_students(path, substr) — все записи, у которых substr входит в fio без учёта регистра
```python
def find_students(path, substr):
    substr = substr.lower()
    rows = load_students(path)
    return [r for r in rows if substr in r["fio"].lower()]
```
#### remove_student(path, fio) — удалить все записи с таким fio, вернуть количество удалённых
```python
def remove_student(path, fio):
    rows = load_students(path)
    rows_update = [r for r in rows if r['fio'] != fio]
    cnt = len(rows) - len(rows_update)
    if cnt > 0: save_students(path, rows_update)
    return cnt
```
#### update_student(path, fio, **fields) — обновить поля первой записи с таким fio; неизвестный ключ — KeyError; результат валидируется; вернуть True, если запись найдена, иначе False
```python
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
```

## Задание 2 - реализация CLI со всеми CRUD функциями
```python
import argparse
from src.lab8.models import format_student, make_student
from src.lab9.group import add_student, list_students, find_students, remove_student, update_student

def students():
    parent_parser = argparse.ArgumentParser(add_help = False)
    parent_parser.add_argument('--db', default = 'data/lab09/students.csv', help = 'Читаемый файл, по умолчанию стоит data/lab09/students.csv')
    parser = argparse.ArgumentParser(description = 'Работа с базой данных студентов')
    sub = parser.add_subparsers(dest = 'command', required = True)

    parser_add = sub.add_parser('add', parents = [parent_parser], help = 'Добавление студента в базу данных')
    parser_add.add_argument('--fio', dest = 'fio', required = True, help = 'ФИО студента')
    parser_add.add_argument('--birthdate', dest = 'birthdate', required = True, help = 'Дата рождения студента')
    parser_add.add_argument('--group', dest = 'group', required = True, help = 'Группа студента')
    parser_add.add_argument('--gpa', type = float, dest = 'gpa', required = True, help = 'GPA студента')

    parser_list = sub.add_parser('list', parents = [parent_parser], help = 'Сортировка по введенному параметру (ФИО или GPA) и вывод базы данных списком')
    parser_list.add_argument('--sort', dest = 'sort', default = None, help = 'Тип сортировки, по умолчанию она выключена')

    parser_find = sub.add_parser('find', parents = [parent_parser], help = 'Поиск студента по ФИО (без учета регистра)')
    parser_find.add_argument('--q', dest = 'string', required = True, help = 'Подстрока с ФИО для поиска')

    parser_remove = sub.add_parser('remove', parents = [parent_parser], help = 'Удаление студента из базы данных')
    parser_remove.add_argument('--fio', dest = 'fio', required = True, help = 'ФИО студента для удаления')

    parser_update = sub.add_parser('update', parents = [parent_parser], help = 'Обновление данных студента по ФИО')
    parser_update.add_argument('--fio', dest = 'fio', required = True, help = 'ФИО по которому будут обновлятся данные')
    parser_update.add_argument('--birthdate', dest = 'birthdate', default = None, help = 'Обновление даты рождения, по умолчанию выкл')
    parser_update.add_argument('--group', dest = 'group', default = None, help = 'Обновление группы, по умолчанию выкл')
    parser_update.add_argument('--gpa', type = float, dest = 'gpa', default = None, help = 'Обновление GPA, по умолчанию выкл')

    args = parser.parse_args()

    if args.command == 'add':
        student = make_student(args.fio, args.birthdate, args.group, args.gpa)
        add_student(args.db, student)
        print(f'{format_student(student)} был добавлен в файл {args.db}')
    elif args.command == 'list':
        students = list_students(args.db, sort_by = args.sort)
        if not students: print(f'{args.db} - пустой')
        else: 
            print(f'Файл {args.db} отсортирован по {args.sort}')
            for s in students: print(format_student(s))
    elif args.command == 'find':
        found = find_students(args.db, args.string)
        if not found: print(f'В файле {args.db} отсутствуют студенты с ФИО {args.string}')
        else:
            print(f'В файле {args.db} с ФИО {args.string} были найдены:')                      
            for s in found: print(format_student(s))
    elif args.command == 'remove':
        cnt = remove_student(args.db, args.fio)
        print(f'Из файла {args.db} было убрано количество студентов (с ФИО {args.fio}) - {cnt}')
    elif args.command == 'update':
        keys = dict()
        if args.birthdate is not None: keys['birthdate'] = args.birthdate
        if args.group is not None: keys['group'] = args.group
        if args.gpa is not None: keys['gpa'] = args.gpa
        if not keys: raise ValueError('В комманде update необходимо изменить хотя бы 1 параметр')
        if update_student(args.db, args.fio, **keys): print(f'В файле {args.db} был изменен студент с ФИО {args.fio} - {keys}')
        else: print(f'Студент {args.fio} не был найден в файле {args.db}')

if __name__ == '__main__':
    students()
```
## Примеры запуска функций CRUD через cli:
### Изначальный csv:
![](../../images/lab09/csv_b4_operations.png)
### Добавление студента:
![](../../images/lab09/add_cli.png)
![](../../images/lab09/add_csv.png)
### Вывод списка (с сортировкой и без):
![](../../images/lab09/list.png)
![](../../images/lab09/list_fio.png)
![](../../images/lab09/list_gpa.png)
### Поиск:
![](../../images/lab09/find.png)
### Обновление:
![](../../images/lab09/update_cli.png)
![](../../images/lab09/update_csv.png)
### Удаление:
![](../../images/lab09/remove_cli.png)
![](../../images/lab09/remove_csv.png)
### Ошибка при попытке добавить студента с GPA не входящим в отрезок:
![](../../images/lab09/gpa_error_add.png)

# Лабораторная №8 – Модель данных без классов: запись Student как словарь, валидация и сериализация
## Задание 1: реализация функций создания, валидации, расчета возраста, форматирования и перевод в и из словаря записи
### Функция make_student - создает запись
```python
def make_student(fio,birthdate,group,gpa):
    values = {'fio': fio, 'birthdate': birthdate, 'group': group, 'gpa': gpa}
    for key in values:
        if key == 'gpa':
            continue
        if not isinstance(values[key], str):
            raise TypeError(f'{key} необходимо вводить строкой, введено {type(fio)}')
        if not values[key].strip():
            raise ValueError(f'{key} не должно быть пустым')
    if not isinstance(gpa,(int,float)):
        raise TypeError(f'GPA должно быть вещественным, введено {type(gpa)}')
    if len(fio.split()) < 3: raise ValueError('Введено неполное ФИО, необходимо указать его полностью')
    if len(fio.split()) > 3: raise ValueError('Введено некорректное ФИО, слишком много символов')
    try:
        born = date.fromisoformat(birthdate)
    except ValueError: raise ValueError(f'Birthdate - некорректная дата {birthdate}, необходимо ввести формат YYYY-MM-DD')
    if born > date.today(): raise ValueError(f'{birthdate} дата позже, чем сегодняшнее число {date.today()}')
    if float(gpa) > 5.0 or float(gpa) < 0.0: raise ValueError('GPA не входит в отрезок [0.0; 5.0]')

    return values
```
### Функция validate_student - валидация готовой записи
```python
def validate_student(rec):
    if not isinstance(rec,dict): raise TypeError(f'Запись должна быть словарем, введено {type(rec)}')
    expected = set(STUDENT_FIELDS)
    given = set(rec)
    if expected != given:
        missing = expected - given
        extra = given - expected
        raise ValueError(f'Неверныц набор ключей: не хватает {missing}, лишние {extra}')
    make_student(**rec)
```
### Функция student_age - рассчет возраста студента с учетом того, было ли у него ДР в этом году
```python
def student_age(rec, today = None):
    birthdate = rec['birthdate']
    if not today:
        today = date.today()
    else:
        try:
            if not isinstance(today,str): raise TypeError(f'Today должно быть строкой, введено {type(today)}')
            today = date.fromisoformat(today)
        except ValueError:
            raise ValueError(f'Today - некорректная дата {today}, необходимо ввести формат YYYY-MM-DD')
    try:
        born = date.fromisoformat(birthdate)
    except ValueError:
        raise ValueError(f'Birthdate - некорректная дата {birthdate}, необходимо ввести формат YYYY-MM-DD')
    if born > today: raise ValueError(f'{birthdate} позже, чем сегодняшний день')
    birthday_done = (today.month, today.day) >= (born.month, born.day)
    if birthday_done: return today.year - born.year
    return today.year - born.year - 1
```
### Функция format_student - форматирует готовую запись для красивого вывода
```python
def format_student(rec: dict):
    parts = rec['fio'].split()
    surname = parts[0]
    initials = ''.join(part[0].upper() + '.' for part in parts[1:])
    group = rec['group']
    age = student_age(rec)
    gpa = f'{rec['gpa']:.2f}'
    return f'{surname} {initials} ({group}), {age} лет, GPA {gpa}'
```
### Функция student_to_dict - создает копию записи
```python
def student_to_dict(rec: dict):
    validate_student(rec)
    return dict(rec)
```
### Функция student_from_dict - читает данные из словаря, создавая запись только с нужными ключами
```python
def student_from_dict(d: dict):
    missing = [key for key in STUDENT_FIELDS if key not in d]
    if missing: raise ValueError(f'Неверный набор ключей, не хватает {missing}')
    rec = make_student(d['fio'], d['birthdate'], d['group'], float(d['gpa']))
    return rec
```
### Пример работы функций через терминал:
![](../../images/lab08/lab8.models.png)
### Для запуска:
```py -m src.lab8.models```

## Задание 2: реализация функций сериализаций из и в json файлы
### Функция students_to_json - сериализация списка записей в json
```python
def students_to_json(students, path):
    data = [student_to_dict(student) for student in students]
    if Path(path).suffix.lower() != '.json': raise ValueError(f'Необходим файл в формате .json: {path}')
    with open(path, 'w', encoding = 'utf-8') as f:
        json.dump(data, f, ensure_ascii= False, indent = 2)
```
### Функция students_from_json - сериализация json в список записей
```python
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
```
### Пример совпадения students_input (чтение) и students_output (вывод)
![](../../images/lab08/st_in.png)
![](../../images/lab08/st_out.png)
### Пример вывода ошибки в терминале
![](../../images/lab08/json_bad.png)
### Для запуска:
```py -m src.lab8.serialize```
#### Сразу как ловим ошибку - выводим ее и останавливаем программу. Лучше указать пользователю на ошибку и где она произошла, чем молча пропустить ее и получить битвый файл, в котором пользователю придется самостоятельно искать недостатки и их причины
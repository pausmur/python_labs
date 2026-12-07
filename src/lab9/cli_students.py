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






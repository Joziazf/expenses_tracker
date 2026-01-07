import sys
import os
import json
import csv
from datetime import date
from decimal import Decimal

file_name_json = 'expenses.json'
file_name_csv = 'expenses.csv'

def check_file_json():
    if not os.path.exists(file_name_json):
        with open(file_name_json, 'w', encoding='UTF-8') as f:
            json.dump([], f)
        return []

    if os.path.getsize(file_name_json) == 0:
        return []

    with open(file_name_json, 'r', encoding='UTF-8') as f:
        return json.load(f)

def export_to_csv(data):
    if not data:
        print('Нет данных для экспорта')
        return

    with open(file_name_csv, 'w', newline='', encoding='UTF-8') as f:
        fieldnames = ['id', 'date', 'description', 'amount', 'category']
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        writer.writeheader()
        for datas in data:
            writer.writerow({
                'id': datas.get('id'),
                'date': datas.get('date'),
                'description': datas.get('description'),
                'amount': datas.get('amount'),
                'category': datas.get('category', '')
            })

    print(f'Экспорт в файл {file_name_csv} завершён')

def save_to_json(data):
    with open(file_name_json, 'w', encoding='UTF-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_next_id(data):
    if not data:
        return 1
    return max([item['id'] for item in data]) + 1

if len(sys.argv) < 2:
    print('Команда не указана')
    sys.exit()

command = sys.argv[1]

if command == 'add':
    if len(sys.argv) < 4:
        print('Недостаточно данных')
        sys.exit()

    amount = sys.argv[2]
    description = sys.argv[3]
    category = sys.argv[4] if len(sys.argv) == 5 else ''

    try:
        amount_decimal = Decimal(amount)
        if amount_decimal <= 0:
            raise ValueError

    except:
        print('Введена неккоректная сумма. Она должна быть положительной')
        sys.exit()

    expenses = check_file_json()

    new_expense = {
        'id': get_next_id(expenses),
        'date': date.today().isoformat(),
        'description': description,
        'amount': str(amount_decimal),
        'category': category
    }

    expenses.append(new_expense)
    save_to_json(expenses)

    print(f'Данные добавлены в {file_name_json}')

elif command == 'list':
    expenses = check_file_json()
    if len(sys.argv) == 2:
        if not(expenses):
            print('Расходов ещё нет')
        else:
            for expense in expenses:
                category = f"({expense['category']})" if expense['category'] else ''
                print(f"[{expense['id']}]. {expense['date']} - {expense['description']} {expense['amount']} {category}")
    elif len(sys.argv) == 3:
        filtered_description = sys.argv[2]
        filtered = [i for i in expenses if i['description'] == filtered_description]

        if filtered:
            for expense in filtered:
                category = f"({expense['category']})" if expense['category'] else ''
                print(f"[{expense['id']}]. {expense['date']} {expense['description']} {expense['amount']} {category}")
        else:
            print('Расходы с таким фильтром не найдены')
            sys.exit()

elif command == 'delete':
    expenses = check_file_json()
    if len(sys.argv) != 3:
        print('Данные указаны неверно')
        sys.exit()

    try:
        id_for_delete = int(sys.argv[2])

    except:
        print('ID должен быть числом')
        sys.exit()

    new_expenses = [expense for expense in expenses if expense['id'] != id_for_delete]

    if len(new_expenses) == len(expenses):
        print(f"Запись с ID {id_for_delete} не найдена")
    else:
        save_to_json(new_expenses)
        print(f"Запись с ID {id_for_delete} была успешно удалена")

elif command == 'summary':

    expenses = check_file_json()
    total_amount = Decimal('0')

    if len(sys.argv) == 2:
        for expense in expenses:
            total_amount += Decimal(expense['amount'])
        print(f"Общая сумма расходов: {total_amount}")

    elif len(sys.argv) == 4:
        if sys.argv[2] != '--month':
            print('Неправильный ввод')
            sys.exit()

        try:
            month = int(sys.argv[3])
            if month < 1 or month > 12:
                raise ValueError

        except:
            print('Месяц должен быть от 1 до 12')
            sys.exit()

        current_year = date.today().year

        for expense in expenses:
            expense_date = date.fromisoformat(expense['date'])

            if expense_date.year == current_year and expense_date.month == month:
                total_amount += Decimal(expense['amount'])

        print(f"Сумма за месяц {month} - {total_amount}")

    else:
        print('Команда не введена')
        sys.exit()

elif command == 'export':
    expenses = check_file_json()
    export_to_csv(expenses)

elif command == '--help':
    print("""   Команды, которые можно использовать:
          1. --help
          2. add <amount> <description> <category>
          3. list
          4. list <description>
          5. delete <id>
          6. summary 
          7. summary --month <month>
          8. export """)
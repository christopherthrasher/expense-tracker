from decimal import Decimal, InvalidOperation
from datetime import date
import database


def validate_expense(data):
    if not isinstance(data, dict):
        raise ValueError('Expense data must be an object.')
    try:
        amount = Decimal(str(data['amount']))
        if not amount.is_finite() or amount <= 0 or amount > Decimal('9999999999.99') or amount != amount.quantize(Decimal('0.01')):
            raise ValueError('Enter a positive amount with at most two decimal places.')
        category = data['category'].strip()
        expense_date = date.fromisoformat(data['date'])
        description = data['description'].strip()
        if not category or not description:
            raise ValueError('Category and description are required.')
    except (KeyError, TypeError, AttributeError, InvalidOperation) as exc:
        raise ValueError('Invalid or missing expense information.') from exc
    return dict(amount=amount, category=category, date=expense_date, description=description)


def add_expense(data):
    return database.insert_expense(validate_expense(data))


def filter_expenses(records, category):
    return [record for record in records if record['category'].casefold() == category.casefold()] if category else records


def calculate_total(records):
    return sum((record['amount'] for record in records), Decimal('0.00'))


def get_expenses(category=None):
    records = filter_expenses(database.fetch_expenses(), category)
    return {'expenses': records, 'total': calculate_total(records)}


def update_expense(id, data):
    return database.update_expense(id, validate_expense(data))


def delete_expense(id):
    return database.delete_expense(id)

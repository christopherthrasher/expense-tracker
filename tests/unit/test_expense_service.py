import unittest
from unittest.mock import patch
from datetime import date
from decimal import Decimal
import expense_service as service


class TestExpenseService(unittest.TestCase):
    def setUp(self):
        self.data = dict(amount='25.00', category=' Food ', date='2026-12-02', description=' Groceries ')
        self.valid = dict(amount=Decimal('25.00'), category='Food', date=date(2026, 12, 2), description='Groceries')
        self.records = [self.valid, dict(self.valid, amount=Decimal('15.00')), dict(self.valid, category='Gas', amount=Decimal('40.00'))]

    def test_validate_valid_expense(self):
        self.assertEqual(service.validate_expense(self.data), self.valid)

    def test_validate_non_dictionary(self):
        with self.assertRaises(ValueError):
            service.validate_expense(None)

    def test_validate_invalid_amounts(self):
        for amount in ['0', '-1', '1.001', '10000000000', 'NaN', 'Infinity', 'abc']:
            with self.subTest(amount=amount):
                with self.assertRaises(ValueError):
                    service.validate_expense(dict(self.data, amount=amount))

    def test_validate_missing_field(self):
        del self.data['amount']
        with self.assertRaises(ValueError):
            service.validate_expense(self.data)

    def test_validate_blank_fields(self):
        for field in ['category', 'description']:
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    service.validate_expense(dict(self.data, **{field: ' '}))

    def test_validate_invalid_date(self):
        with self.assertRaises(ValueError):
            service.validate_expense(dict(self.data, date='2026-02-30'))

    @patch('expense_service.database.insert_expense')
    def test_add_expense(self, insert):
        insert.return_value = 1
        self.assertEqual(service.add_expense(self.data), 1)
        insert.assert_called_once_with(self.valid)

    @patch('expense_service.database.insert_expense')
    def test_add_invalid_expense(self, insert):
        with self.assertRaises(ValueError):
            service.add_expense(dict(self.data, amount='-1'))
        insert.assert_not_called()

    def test_filter_expenses(self):
        self.assertEqual(service.filter_expenses(self.records, 'food'), self.records[:2])
        self.assertEqual(service.filter_expenses(self.records, None), self.records)
        self.assertEqual(service.filter_expenses(self.records, 'Other'), [])

    def test_calculate_total(self):
        self.assertEqual(service.calculate_total(self.records), Decimal('90.00'))
        self.assertEqual(service.calculate_total([]), Decimal('0.00'))

    @patch('expense_service.database.fetch_expenses')
    def test_get_expenses(self, fetch):
        fetch.return_value = self.records
        self.assertEqual(service.get_expenses('Food'), {'expenses': self.records[:2], 'total': Decimal('40.00')})
        fetch.assert_called_once_with()

    @patch('expense_service.database.update_expense')
    def test_update_expense(self, update):
        update.return_value = dict(self.valid, id=1)
        self.assertEqual(service.update_expense(1, self.data), update.return_value)
        update.assert_called_once_with(1, self.valid)

    @patch('expense_service.database.delete_expense')
    def test_delete_expense(self, delete):
        delete.return_value = True
        self.assertTrue(service.delete_expense(1))
        delete.assert_called_once_with(1)
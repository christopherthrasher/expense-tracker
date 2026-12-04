import unittest
from unittest.mock import patch
from datetime import date
from decimal import Decimal
from psycopg.rows import dict_row
import database


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.data = dict(amount=Decimal('25.00'), category='Food', date=date(2026, 12, 2), description='Groceries')
        self.record = dict(self.data, id=1)

    @patch.dict('os.environ', {'DATABASE_URL': 'postgresql://test/test'})
    @patch('database.psycopg.connect')
    def test_connect(self, connect):
        self.assertIs(database.connect(), connect.return_value)
        connect.assert_called_once_with('postgresql://test/test', row_factory=dict_row)

    @patch('database.connect')
    def test_insert_expense(self, connect):
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.fetchone.return_value = {'id': 1}
        self.assertEqual(database.insert_expense(self.data), 1)
        conn.execute.assert_called_once_with('INSERT INTO expenses (amount, category, date, description) VALUES (%(amount)s, %(category)s, %(date)s, %(description)s) RETURNING id', self.data)

    @patch('database.connect')
    def test_fetch_expenses(self, connect):
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.fetchall.return_value = [self.record]
        self.assertEqual(database.fetch_expenses(), [self.record])
        conn.execute.assert_called_once_with('SELECT * FROM expenses ORDER BY id')

    @patch('database.connect')
    def test_update_expense(self, connect):
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.fetchone.return_value = self.record
        self.assertEqual(database.update_expense(1, self.data), self.record)
        conn.execute.assert_called_once_with('UPDATE expenses SET amount=%(amount)s, category=%(category)s, date=%(date)s, description=%(description)s WHERE id=%(id)s RETURNING *', dict(self.data, id=1))

    @patch('database.connect')
    def test_update_missing_expense(self, connect):
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.fetchone.return_value = None
        self.assertIsNone(database.update_expense(99, self.data))

    @patch('database.connect')
    def test_delete_expense(self, connect):
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.rowcount = 1
        self.assertTrue(database.delete_expense(1))
        conn.execute.assert_called_once_with('DELETE FROM expenses WHERE id=%s', (1,))

    @patch('database.connect')
    def test_delete_missing_expense(self, connect):
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.rowcount = 0
        self.assertFalse(database.delete_expense(99))
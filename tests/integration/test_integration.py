import os
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import psycopg
from psycopg.rows import dict_row
from werkzeug.http import http_date
from app import app


class TestExpenseIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.url = os.environ['DATABASE_URL']
        with psycopg.connect(cls.url) as conn:
            if conn.execute('SELECT current_database()').fetchone()[0] != 'expense_tracker_test':
                raise RuntimeError('Integration tests require expense_tracker_test database.')
            schema = Path(__file__).resolve().parents[2] / 'schema.sql'
            conn.execute(schema.read_text())

    def setUp(self):
        self.client = app.test_client()
        self.clear_database()
        self.addCleanup(self.clear_database)
        self.data = dict(amount='25.00', category='Food', date='2026-12-02', description='Groceries')

    def query(self, sql, params=()):
        with psycopg.connect(self.url, row_factory=dict_row) as conn:
            result = conn.execute(sql, params)
            return result.fetchall() if result.description else None

    def clear_database(self):
        self.query('DELETE FROM expenses')

    def seed(self, amount='25.00', category='Food', description='Groceries'):
        return self.query(
            'INSERT INTO expenses (amount, category, date, description) VALUES (%s, %s, %s, %s) RETURNING *',
            (amount, category, '2026-12-02', description)
        )[0]

    def expected_row(self, expense_id, data):
        return dict(id=expense_id, amount=Decimal(data['amount']), category=data['category'],
                    date=date.fromisoformat(data['date']), description=data['description'])

    def json_row(self, row):
        return dict(row, amount=str(row['amount']), date=http_date(row['date']))

    def test_add_expense(self):
        response = self.client.post('/expenses', json=self.data)
        self.assertEqual(response.status_code, 201)
        expense_id = response.get_json()['id']
        self.assertIsInstance(expense_id, int)
        self.assertEqual(self.query('SELECT * FROM expenses'), [self.expected_row(expense_id, self.data)])

    def test_retrieve_expenses(self):
        first = self.seed()
        second = self.seed('40.00', 'Gas', 'Gas station')
        response = self.client.get('/expenses')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['expenses'], [self.json_row(first), self.json_row(second)])

    def test_update_expense(self):
        first = self.seed()
        second = self.seed('40.00', 'Gas', 'Gas station')
        updated = dict(amount='30.00', category='Household', date='2026-12-03', description='Supplies')
        response = self.client.put(f"/expenses/{first['id']}", json=updated)
        self.assertEqual(response.status_code, 200)
        expected = self.expected_row(first['id'], updated)
        self.assertEqual(response.get_json(), self.json_row(expected))
        self.assertEqual(self.query('SELECT * FROM expenses ORDER BY id'), [expected, second])

    def test_delete_expense(self):
        first = self.seed()
        second = self.seed('40.00', 'Gas', 'Gas station')
        response = self.client.delete(f"/expenses/{first['id']}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'deleted': True})
        self.assertEqual(self.query('SELECT * FROM expenses'), [second])

    def test_filter_and_total(self):
        first = self.seed('10.00', 'Food', 'Breakfast')
        second = self.seed('15.00', 'Food', 'Lunch')
        self.seed('20.00', 'Transport', 'Bus')
        response = self.client.get('/expenses?category=Food')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            'expenses': [self.json_row(first), self.json_row(second)], 'total': '25.00'
        })

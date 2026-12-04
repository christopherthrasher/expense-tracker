import unittest
from unittest.mock import patch
from app import app


class TestApp(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.data = dict(amount='25.00', category='Food', date='2026-12-02', description='Groceries')
        self.record = dict(self.data, id=1)

    @patch('app.render_template')
    def test_index(self, render):
        render.return_value = 'Expense Tracker'
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_data(as_text=True), 'Expense Tracker')
        render.assert_called_once_with('index.html')

    @patch('app.service.add_expense')
    def test_add_expense(self, add):
        add.return_value = 1
        response = self.client.post('/expenses', json=self.data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json(), {'id': 1})
        add.assert_called_once_with(self.data)

    @patch('app.service.add_expense')
    def test_invalid_expense(self, add):
        add.side_effect = ValueError('Invalid expense')
        response = self.client.post('/expenses', json={})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {'error': 'Invalid expense'})

    @patch('app.service.get_expenses')
    def test_get_expenses(self, get):
        get.return_value = {'expenses': [self.record], 'total': '25.00'}
        response = self.client.get('/expenses')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), get.return_value)
        get.assert_called_once_with(None)

    @patch('app.service.get_expenses')
    def test_get_filtered_expenses(self, get):
        get.return_value = {'expenses': [self.record], 'total': '25.00'}
        response = self.client.get('/expenses?category=Food')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), get.return_value)
        get.assert_called_once_with('Food')

    @patch('app.service.update_expense')
    def test_update_expense(self, update):
        update.return_value = self.record
        response = self.client.put('/expenses/1', json=self.data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), self.record)
        update.assert_called_once_with(1, self.data)

    @patch('app.service.update_expense')
    def test_update_missing_expense(self, update):
        update.return_value = None
        response = self.client.put('/expenses/99', json=self.data)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {'error': 'Expense not found.'})

    @patch('app.service.delete_expense')
    def test_delete_expense(self, delete):
        delete.return_value = True
        response = self.client.delete('/expenses/1')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'deleted': True})
        delete.assert_called_once_with(1)

    @patch('app.service.delete_expense')
    def test_delete_missing_expense(self, delete):
        delete.return_value = False
        response = self.client.delete('/expenses/99')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {'error': 'Expense not found.'})

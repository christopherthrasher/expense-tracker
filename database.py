import os
import psycopg
from psycopg.rows import dict_row


def connect():
    return psycopg.connect(os.environ['DATABASE_URL'], row_factory=dict_row)


def insert_expense(data):
    with connect() as conn:
        return conn.execute('INSERT INTO expenses (amount, category, date, description) VALUES (%(amount)s, %(category)s, %(date)s, %(description)s) RETURNING id', data).fetchone()['id']


def fetch_expenses():
    with connect() as conn:
        return conn.execute('SELECT * FROM expenses ORDER BY id').fetchall()


def update_expense(id, data):
    with connect() as conn:
        return conn.execute('UPDATE expenses SET amount=%(amount)s, category=%(category)s, date=%(date)s, description=%(description)s WHERE id=%(id)s RETURNING *', {**data, 'id': id}).fetchone()


def delete_expense(id):
    with connect() as conn:
        return conn.execute('DELETE FROM expenses WHERE id=%s', (id,)).rowcount == 1

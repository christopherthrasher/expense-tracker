from flask import Flask, jsonify, render_template, request
import expense_service as service

app = Flask(__name__)


@app.errorhandler(ValueError)
def invalid_input(error):
    return jsonify(error=str(error)), 400


@app.get('/')
def index():
    return render_template('index.html')


@app.post('/expenses')
def add():
    return jsonify(id=service.add_expense(request.get_json(silent=True))), 201


@app.get('/expenses')
def retrieve():
    return jsonify(service.get_expenses(request.args.get('category')))


@app.put('/expenses/<int:id>')
def update(id):
    record = service.update_expense(id, request.get_json(silent=True))
    if record is None:
        return jsonify(error='Expense not found.'), 404
    return jsonify(record)


@app.delete('/expenses/<int:id>')
def delete(id):
    if not service.delete_expense(id):
        return jsonify(error='Expense not found.'), 404
    return jsonify(deleted=True)

from flask import Flask, render_template, jsonify, request
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('endorfina.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/products')
def get_products():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE is_available = 1 ORDER BY category, name")
    products = cursor.fetchall()
    conn.close()
    
    return jsonify([{
        'id': p['id'],
        'name': p['name'],
        'description': p['description'],
        'price': p['price'],
        'category': p['category'],
        'photo_id': p['photo_id']
    } for p in products])

@app.route('/api/cart/<int:user_id>')
def get_cart(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT cart.id, products.name, cart.quantity, products.price, products.photo_id
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = ?
    ''', (user_id,))
    items = cursor.fetchall()
    conn.close()
    
    return jsonify([{
        'id': i['id'],
        'name': i['name'],
        'quantity': i['quantity'],
        'price': i['price'],
        'photo_id': i['photo_id']
    } for i in items])

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, 1)",
        (data['user_id'], data['product_id'])
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/cart/remove/<int:item_id>', methods=['DELETE'])
def remove_from_cart(item_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cart WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
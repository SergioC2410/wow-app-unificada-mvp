"""
API REST Mock para MVP de WOW App Unificada.
Genera la DB SQLite automáticamente al iniciar.
"""
import sqlite3
import os
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
# Habilitar CORS es vital para que Vue (puerto 5173) pueda comunicarse con Flask (puerto 5000)
CORS(app)

DB_NAME = "wow_mock.db"

def init_db():
    """Inicializa la base de datos y carga datos de prueba (Seeders) si no existe."""
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Tabla de Usuario
        cursor.execute('''
            CREATE TABLE usuario (
                id INTEGER PRIMARY KEY,
                usuario TEXT,
                correo TEXT,
                plan TEXT,
                estado_red TEXT
            )
        ''')
        
        # Tabla de Facturas
        cursor.execute('''
            CREATE TABLE facturas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER,
                numero_factura TEXT,
                fecha_emision TEXT,
                monto REAL,
                estado TEXT
            )
        ''')
        
        # Insertar usuario de prueba (Sergio)
        cursor.execute('''
            INSERT INTO usuario (id, usuario, correo, plan, estado_red) 
            VALUES (1, 'sercontreras', 'sergiocontreraslopez607@gmail.com', 'WOW 450/450', 'Online')
        ''')
        
        # Insertar facturas (Una pagada, una vencida)
        cursor.executemany('''
            INSERT INTO facturas (usuario_id, numero_factura, fecha_emision, monto, estado) 
            VALUES (?, ?, ?, ?, ?)
        ''', [
            (1, '202602021368', '01/04/2026', 16.00, 'Pagado'),
            (1, '010581692026', '16/04/2026', 16.00, 'Due')
        ])
        
        conn.commit()
        conn.close()
        print("Base de datos SQLite y Seeders inicializados correctamente.")

@app.route('/api/login', methods=['POST'])
def login():
    """Simula el login validando si el usuario existe en la DB."""
    data = request.get_json()
    usuario = data.get('usuario')
    correo = data.get('correo')
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM usuario WHERE usuario=? AND correo=?", (usuario, correo))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return jsonify({"status": "success", "user_id": user[0]}), 200
    else:
        return jsonify({"status": "error", "message": "Credenciales inválidas"}), 401

@app.route('/api/usuario/<int:user_id>/dashboard', methods=['GET'])
def get_dashboard(user_id):
    """Devuelve el estado del usuario y sus facturas para el Dashboard."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Obtener info del usuario
    cursor.execute("SELECT plan, estado_red FROM usuario WHERE id=?", (user_id,))
    user_info = cursor.fetchone()
    
    # Obtener facturas
    cursor.execute("SELECT numero_factura, fecha_emision, monto, estado FROM facturas WHERE usuario_id=?", (user_id,))
    facturas = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return jsonify({
        "plan": user_info['plan'],
        "estado": user_info['estado_red'],
        "facturas": facturas
    }), 200

if __name__ == '__main__':
    init_db()
    # Ejecutamos en debug mode para facilitar el desarrollo
    app.run(debug=True, port=5000)
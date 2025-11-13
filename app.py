from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json, os

app = Flask(__name__, static_folder="frontend")
CORS(app)

DATA_PATH = os.path.join(os.path.dirname(__file__), 'data', 'ranking.json')

def cargar_ranking():
    if not os.path.exists(DATA_PATH):
        return []
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        try: return json.load(f)
        except: return []

def guardar_ranking(ranking):
    with open(DATA_PATH, 'w', encoding='utf-8') as f:
        json.dump(ranking, f, indent=2, ensure_ascii=False)

# API
@app.route('/ranking', methods=['GET'])
def obtener_ranking():
    ranking = sorted(cargar_ranking(), key=lambda x: x['puntaje'], reverse=True)
    return jsonify(ranking[:100])

@app.route('/ranking', methods=['POST'])
def agregar_puntaje():
    data = request.get_json()
    nombre, puntaje = data.get('nombre'), data.get('puntaje')
    if not nombre or puntaje is None: return jsonify({'error':'Faltan datos'}),400
    ranking = cargar_ranking()
    ranking.append({'nombre':nombre,'puntaje':puntaje})
    ranking = sorted(ranking,key=lambda x:x['puntaje'],reverse=True)
    guardar_ranking(ranking)
    return jsonify({'mensaje':'Puntaje agregado'}),201

@app.route('/ranking/reset', methods=['POST'])
def resetear_ranking():
    guardar_ranking([])
    return jsonify({'mensaje':'Ranking reiniciado'})

# SERVIR FRONTEND
@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('frontend', path)

if __name__ == '__main__':
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    if not os.path.exists(DATA_PATH):
        guardar_ranking([])
    app.run(host='0.0.0.0', port=5000, debug=True)

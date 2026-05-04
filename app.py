# app.py — Tic Tac Toe com MLP | T1 IA 2026
# Humano (X) vs Máquina aleatória (O) · MLP classifica o estado a cada jogada
#
# Como rodar:
#   pip install flask joblib scikit-learn numpy
#   python app.py
#   Acesse: http://localhost:5032

import os
import random

import joblib
from flask import Flask, jsonify, render_template, request

# ── App ────────────────────────────────────────────────────────────────────────
app = Flask(__name__)

# ── Carrega modelo ─────────────────────────────────────────────────────────────
MODEL_PATH = os.path.join('models', 'mlp_model.pkl')

try:
    modelo_mlp = joblib.load(MODEL_PATH)
    print("✓ Modelo MLP carregado com sucesso!")
except FileNotFoundError:
    print(f"✗ ERRO: {MODEL_PATH} não encontrado.")
    print("  → Coloque o arquivo .pkl na pasta models/")
    modelo_mlp = None

# ── Lógica do jogo ─────────────────────────────────────────────────────────────
def estado_real(tab):
    """Calcula o estado real do tabuleiro."""
    combos = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
    for c in combos:
        if tab[c[0]] == tab[c[1]] == tab[c[2]] == 1:  return 'X vence'
        if tab[c[0]] == tab[c[1]] == tab[c[2]] == -1: return 'O vence'
    if 0 not in tab:
        return 'Empate'
    for jogador in [1, -1]:
        for c in combos:
            vals = [tab[i] for i in c]
            if vals.count(jogador) == 2 and vals.count(0) == 1:
                return 'Possibilidade de Fim de Jogo'
    return 'Tem jogo'


def converter_para_onehot(tabuleiro):
    """Converte o tabuleiro de 9 valores (0, 1, -1) para 27 colunas binárias.
    Ordem gerada pelo pd.get_dummies() no Colab: _b (vazio), _o (máquina), _x (humano).
    """
    features = []
    for val in tabuleiro:
        if val == 0:     # 'b' — vazio
            features.extend([True, False, False])
        elif val == -1:  # 'o' — máquina
            features.extend([False, True, False])
        elif val == 1:   # 'x' — humano
            features.extend([False, False, True])
    return [features]  # lista 2-D exigida pelo scikit-learn

# ── Rotas ──────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/jogar', methods=['POST'])
def api_jogar():
    data       = request.get_json()
    tabuleiro  = data['tabuleiro']
    tab_onehot = converter_para_onehot(tabuleiro)
    predicao   = modelo_mlp.predict(tab_onehot)[0]
    real       = estado_real(tabuleiro)
    return jsonify({'predicao_mlp': predicao, 'estado_real': real})


@app.route('/api/jogada_maquina', methods=['POST'])
def api_maquina():
    data      = request.get_json()
    tabuleiro = data['tabuleiro']
    vazias    = [i for i, v in enumerate(tabuleiro) if v == 0]
    posicao   = random.choice(vazias) if vazias else -1
    return jsonify({'posicao': posicao})

# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("\n" + "─"*50)
    print("  Tic Tac Toe — IA com MLP")
    print("  http://localhost:5032")
    print("─"*50 + "\n")
    app.run(debug=True, port=5032)

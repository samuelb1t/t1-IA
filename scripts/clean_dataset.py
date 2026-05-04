import pandas as pd
import numpy as np
import random

# Regras para checar o tabuleiro
def check_winner(board, player):
    lines = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8], # Linhas
        [0, 3, 6], [1, 4, 7], [2, 5, 8], # Colunas
        [0, 4, 8], [2, 4, 6]             # Diagonais
    ]
    return any(all(board[i] == player for i in line) for line in lines)

def is_draw(board):
    return 'b' not in board and not check_winner(board, 'x') and not check_winner(board, 'o')

def has_win_possibility(board):
    if check_winner(board, 'x') or check_winner(board, 'o'):
        return False
    lines = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8], 
        [0, 3, 6], [1, 4, 7], [2, 5, 8], 
        [0, 4, 8], [2, 4, 6]             
    ]
    for line in lines:
        values = [board[i] for i in line]
        if (values.count('x') == 2 and values.count('b') == 1) or \
           (values.count('o') == 2 and values.count('b') == 1):
            return True
    return False

# 1. Carregar e reclassificar o dataset original
with open('tic-tac-toe.data', 'r') as f:
    raw_data = [line.strip().split(',') for line in f.readlines()]

x_vence, o_vence, empate = [], [], []

for row in raw_data:
    board = row[:9]
    if check_winner(board, 'x'):
        x_vence.append(board + ['X vence'])
    elif check_winner(board, 'o'):
        o_vence.append(board + ['O vence'])
    elif is_draw(board):
        empate.append(board + ['Empate'])

# 2. Gerar instâncias sintéticas para estados intermediários
tem_jogo, possibilidade = [], []

while len(tem_jogo) < 200 or len(possibilidade) < 200:
    # Cria um tabuleiro aleatório válido em andamento
    board = ['b'] * 9
    num_pieces = random.randint(1, 6) # Tabuleiros não cheios
    positions = random.sample(range(9), num_pieces)
    
    turn = 'x'
    for pos in positions:
        board[pos] = turn
        turn = 'o' if turn == 'x' else 'x'
        
    if not check_winner(board, 'x') and not check_winner(board, 'o'):
        if has_win_possibility(board):
            if len(possibilidade) < 200:
                possibilidade.append(board + ['Possibilidade de Fim de Jogo'])
        else:
            if len(tem_jogo) < 200:
                tem_jogo.append(board + ['Tem jogo'])

# 3. Balanceamento (200 amostras cravadas por classe)
random.seed(42) # Para reprodutibilidade
x_vence_bal = random.sample(x_vence, 200)
o_vence_bal = random.sample(o_vence, 200)
tem_jogo_bal = random.sample(tem_jogo, 200)
possibilidade_bal = random.sample(possibilidade, 200)

# Oversampling para a classe Empate (já que existem poucas instâncias reais)
empate_bal = [random.choice(empate) for _ in range(200)]

# 4. Consolidar e exportar
final_dataset = x_vence_bal + o_vence_bal + empate_bal + tem_jogo_bal + possibilidade_bal
random.shuffle(final_dataset) # Misturar os dados

columns = ['TL', 'TM', 'TR', 'ML', 'MM', 'MR', 'BL', 'BM', 'BR', 'Classe']
df = pd.DataFrame(final_dataset, columns=columns)
df.to_csv('dataset_balanceado.csv', index=False)
print("Dataset gerado com sucesso: 1000 linhas, 200 amostras por classe.")
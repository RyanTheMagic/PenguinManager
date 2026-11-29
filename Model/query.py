import sqlite3
from . import conectarBD

#Arquivo de query rápidas!
#Comando para executar:python -m Model.query

def query():
    conexao = conectarBD.conectarBanco()
    cursor = conexao.cursor()

    cursor.execute('''
    UPDATE RELATORIO_MOVIMENTACOES set bancoIDdestino = bancoID where numped <> 64 and categID <> 9 and bancoIDdestino is null
''')

    conexao.commit()

query()
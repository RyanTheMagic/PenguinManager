import sqlite3
from . import conectarBD

#Arquivo de query rápidas!
#Comando para executar:python -m Model.query

def query():
    conexao = conectarBD.conectarBanco()
    cursor = conexao.cursor()

    cursor.execute('''
    ALTER TABLE RELATORIO_MOVIMENTACOES
    ADD COLUMN bancoIDdestino INTEGER DEFAULT NULL
    REFERENCES BANCOS_USUARIO(bancoID);
''')

    conexao.commit()

query()
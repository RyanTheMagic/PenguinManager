import sqlite3
from . import conectarBD

#Arquivo de query rápidas!
#Comando para executar:python -m Model.query

def query():
    conexao = conectarBD.conectarBanco()
    cursor = conexao.cursor()

    cursor.execute('''
    INSERT INTO USUARIOS (nomeUsuario,login,senha) values (?,?,?)
''', ("Ryan Lucas", "RyanVAL000", "0989"))

    conexao.commit()

query()
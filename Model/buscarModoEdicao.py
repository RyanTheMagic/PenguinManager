import sqlite3
from . import conectarBD

def buscarModoEdicao(login: str):
    conexao = conectarBD.conectarBanco()
    conexao.row_factory = sqlite3.Row

    cursor = conexao.cursor()

    cursor.execute('''
        SELECT
        tokenAccount,
        nomeUsuario,
        login,
        senha,
        modoEdicao
        from USUARIOS
        where
        login = ?
''', (login,))

    resultado = cursor.fetchone()

    cursor.close()
    conexao.close()

    if resultado is None:
        {   
            'nomeUsuario': "Guest",
            'modoEdicao': 0
            }

    return dict(resultado)

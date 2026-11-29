import sqlite3
from . import conectarBD
from datetime import datetime

def buscarCategMes(categID: int, mes_ano: datetime):
    conexao = conectarBD.conectarBanco()
    conexao.row_factory = sqlite3.Row
    cursor = conexao.cursor()

    cursor.execute('''
    SELECT
    (
        substr(data_hora,7,4) || '-' ||
        substr(data_hora,4,2) 
    ) as mes_ano,
    categID,
    sum(valorMov) as total
    from VIEW_MOVIMENTACOES

    where 
    categID = ?
    and mes_ano = ?

    group by
    mes_ano,
    categID
    order by
    mes_ano
''', (categID, mes_ano))

    resultado = cursor.fetchone()

    cursor.close()
    conexao.close()
    if resultado is None:
        return {'total': 0.0}

    return dict(resultado)

#buscar Movimentacoes de Deposito
def buscarCategDep(categID1:int, mes_ano: datetime, bancoID: int, categID2=None):
    conexao = conectarBD.conectarBanco()
    conexao.row_factory = sqlite3.Row

    cursor = conexao.cursor()

    if categID2 is None:
        cursor.execute('''
        SELECT
            (
                substr(data_hora,7,4) || '-' ||
                substr(data_hora,4,2) 
            ) as mes_ano,
            sum(valorMov) as total
            from VIEW_MOVIMENTACOES

            where 
            (categID = ?)
            and mes_ano = ?
            and bancoID = ?

            group by
            mes_ano
            order by
            mes_ano
    ''',     (categID1, mes_ano, bancoID))
    else: 
        cursor.execute('''
                SELECT
                    (
                        substr(data_hora,7,4) || '-' ||
                        substr(data_hora,4,2) 
                    ) as mes_ano,
                    sum(valorMov) as total
                    from VIEW_MOVIMENTACOES
        
                    where 
                    (categID = ? or categID = ?)
                    and mes_ano = ?
                    and bancoID = ?
        
                    group by
                    mes_ano
                    order by
                    mes_ano
            ''',     (categID1, categID2, mes_ano, bancoID))

    resultado = cursor.fetchone()

    cursor.close()
    conexao.close()
    if resultado is None:
        return {'total': 0.0}

    return dict(resultado)
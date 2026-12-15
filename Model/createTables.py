import sqlite3

conexao = sqlite3.connect('bot.db')
cursor = conexao.cursor()

cursor.executescript('''
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS USUARIOS (
        tokenAccount INTEGER PRIMARY KEY AUTOINCREMENT,
        nomeUsuario varchar(255) not null,
        login varchar(255) not null unique collate nocase,
        senha varchar(255) not null,
        modoEdicao INTEGER NOT NULL DEFAULT 0 CHECK (modo_edicao IN (0, 1)),
    );

    CREATE TABLE IF NOT EXISTS BANCOS_USUARIO (
        bancoID INTEGER PRIMARY KEY AUTOINCREMENT,
        nomeBanco varchar(255) not null,
        saldoBanco REAL not null default 0,
        cofrinhoBanco REAL not null default 0,
        emojiBanco varchar(10) not null default '🏦'
    );

    CREATE TABLE IF NOT EXISTS CATEGORIAS_TRANSFERENCIA (
        categID INTEGER PRIMARY KEY AUTOINCREMENT,
        nomeCategoria varchar(255) not null,
        tipoTransf int not null,
        emojiCategoria varchar(10) not null default '📊'
    );

    CREATE TABLE IF NOT EXISTS RELATORIO_MOVIMENTACOES (
        numped INTEGER PRIMARY KEY AUTOINCREMENT,
        valorMov REAL not null default 0,
        data_hora TEXT DEFAULT (strftime('%d-%m-%Y %H:%M:%S', 'now', 'localtime')),
        categID integer not null,
        bancoID integer not null,
        bancoIDdestino integer not null,
        foreign key (categID) references CATEGORIAS_TRANSFERENCIA(categID),
        foreign key (bancoID) references BANCOS_USUARIO(bancoID),
        foreign key (bancoIDdestino) references BANCOS_USUARIO(bancoID)
    );

    CREATE TABLE IF NOT EXISTS CATEGORIAS_TIPOOPER (
        tipooperID integer primary key autoincrement,
        nomeTipoOper varchar(255) not null
    );
    DROP VIEW IF EXISTS VIEW_MOVIMENTACOES;

    CREATE VIEW VIEW_MOVIMENTACOES AS
    select
    RELATORIO_MOVIMENTACOES.numped,
    RELATORIO_MOVIMENTACOES.valorMov,
    RELATORIO_MOVIMENTACOES.data_hora,
    RELATORIO_MOVIMENTACOES.categID,
    CATEGORIAS_TRANSFERENCIA.nomeCategoria as categoria,
    CATEGORIAS_TRANSFERENCIA.tipoTransf as tipoOperID,
    CATEGORIAS_TIPOOPER.nomeTipoOper as tipoOperacao,
    RELATORIO_MOVIMENTACOES.bancoID,
    bancoOrigem.nomeBanco as banco,
    RELATORIO_MOVIMENTACOES.bancoIDdestino as bancoID_destino,
    bancoDestino.nomeBanco as bancoDestino
    from RELATORIO_MOVIMENTACOES

    left join BANCOS_USUARIO bancoOrigem
    on bancoOrigem.bancoID = RELATORIO_MOVIMENTACOES.bancoID

    left join BANCOS_USUARIO bancoDestino
    on bancoDestino.bancoID = RELATORIO_MOVIMENTACOES.bancoIDdestino

    left join CATEGORIAS_TRANSFERENCIA
    on CATEGORIAS_TRANSFERENCIA.categID = RELATORIO_MOVIMENTACOES.categID

    left join CATEGORIAS_TIPOOPER
    on CATEGORIAS_TIPOOPER.tipooperID = CATEGORIAS_TRANSFERENCIA.tipoTransf;

    CREATE TRIGGER IF NOT EXISTS definir_banco_destino
    AFTER INSERT ON RELATORIO_MOVIMENTACOES
    FOR EACH ROW
    WHEN NEW.bancoIDdestino IS NULL
    BEGIN
        UPDATE RELATORIO_MOVIMENTACOES
        SET bancoIDdestino = NEW.bancoID
        WHERE numped = NEW.numped;
    END;
''')

conexao.commit()

cursor.close()
conexao.close()

#CREATE TABLE IF NOT EXISTS BANCOS_USUARIO (
#        bancoID INTEGER PRIMARY KEY AUTOINCREMENT,
#        nomeBanco varchar(255) not null,
#        saldoBanco REAL);
import os
from dotenv import load_dotenv
import telebot
from datetime import datetime
from telebot import types
from Model.transferenciaBanco import transfBanco
from Model.transferenciaBanco import saqueBanco
from Model.transferenciaBanco import depositoBanco
from Model.transferenciaBanco import guardarDinheiro
from Model.transferenciaBanco import sacarCofre
from Model.listarBancos import listarBancos
from Model.listarBancos import listarBancosExcept
from Model.listarCategoriasTransf import listarCategoriasTransf
from Model.buscarModoEdicao import buscarModoEdicao
from Model.buscarUltMov import buscarUltMov
from Model.especificarBanco import especificarBanco
from Model.especificarTipoTransfCateg import especificarTipoTransfCateg
from Model.especificarCateg import especificarCateg
from Model.buscarMovTipoOper import buscarMovTipoOper
from Model.buscarCategMes import buscarCategMes
from Model.buscarCategMes import buscarCategDep

load_dotenv()

senha = []
textoSenha = ""

login = 'RyanVAL000'
bot = telebot.TeleBot(os.getenv("tokenAPI"))

@bot.message_handler(['inicio'])
def inicioMenu(msg: types.Message):
    global senha

    teclado = types.InlineKeyboardMarkup(row_width=3)
    botoes = []

    for i in range(9):
        botao = types.InlineKeyboardButton(
            f"{i+1}",
            callback_data=f"digitaSenha:{i+1}:{len(senha)}"
        )

        botoes.append(botao)

    teclado.add(*botoes)

    bot.send_message(msg.chat.id,"Digite sua senha",
                     reply_markup=teclado)
    
    @bot.callback_query_handler(func=lambda clique: clique.data.split(':')[0] == 'digitaSenha')
    def tratamentoSenha(clique: types.CallbackQuery):
        bot.answer_callback_query(clique.id)

        global senha
        global textoSenha

        teclado = types.InlineKeyboardMarkup(row_width=3)
        botoes = []
        
        for i in range(9):
            botao = types.InlineKeyboardButton(
                f"{i+1}",
                callback_data=f"digitaSenha:{i+1}:{len(senha)}"
            )
    
            botoes.append(botao)
        
        teclado.add(*botoes)

        senha.append(clique.data.split(':')[1])

        if len(senha) >= 5:
            for digito in senha:
                    textoSenha += digito
            
            bot.edit_message_text(f"Encerrado: {senha} {len(senha)} {textoSenha}",clique.message.chat.id,clique.message.message_id)
        else:
            bot.edit_message_text(f"Digito reconhedo! (Restam {5 - len(senha)} digitos)",
                                  clique.message.chat.id,
                                  clique.message.message_id,
                                  reply_markup=teclado)

    @bot.callback_query_handler(func=lambda clique: clique.data.split(':')[0] == 'digitaSenha' and clique.data.split(':')[2] >= 5)
    def processarSenha(clique:types.CallbackQuery):
        global senha
        global textoSenha

        for digito in senha:
            textoSenha += digito

        bot.send_message(clique.message.chat.id,f"Sua senha final é: {textoSenha}")
  

@bot.message_handler(['start'])
def testeMenu(msg: types.Message):
    tecladoTeste = types.InlineKeyboardMarkup(row_width=3)
    botoes = []
    for categoria in especificarTipoTransfCateg(0):
        botao = types.InlineKeyboardButton(
            f"{categoria['nomeCategoria']}",
            callback_data=str({categoria['categID']})
        )
        botoes.append(botao)

    tecladoTeste.add(*botoes)

    bot.send_message(msg.chat.id,
                     "Fala meu Teste",
                     reply_markup=tecladoTeste)


@bot.message_handler(["menu"])
def mostrarMenuPrincipal(msg:types.Message): #Define que o menu vai abrir quando for digitado /menu
    tecladoMenuPrincipal = types.InlineKeyboardMarkup(row_width=2) #Cria teclado do Menu
    ultMov = buscarUltMov()

    saldoPrincipal = 0
    cofre = 0

    for banco in listarBancos():
        saldoPrincipal += banco['saldoBanco']
        cofre += banco['cofrinhoBanco']

    patrimonio = saldoPrincipal + cofre

    botao_nome = types.InlineKeyboardButton(
        "Bancos 🪙",
        callback_data="manager_banco" #ID do Botão
    )
    botao_sobre = types.InlineKeyboardButton(
        "Editar descrição",
        callback_data="editar_descricao"
    )

    tecladoMenuPrincipal.add(botao_nome, botao_sobre) #Adiciona os botões

    if (ultMov['bancoID'] == ultMov['bancoID_destino']):
        mensagemMenuPrin = f'<b>PENGUIN BOT - MENU PRINCIPAL</b>\nFala meu nobre, seja Bem-vindo!\nSou o PenguinBot 🐧. Do que precisas hoje?\n\n━━━━━━━━━━━━━━\n<b>💰 Patrimônio: R$ {patrimonio}\n💵 Em contas: R$ {saldoPrincipal}\n🐷 Nos cofres: R$ {cofre}</b>\n━━━━━━━━━━━━━━\n\n<b>🕐 Última Movimentação: \n{buscarUltMov()['emojiCategoria']} {buscarUltMov()['categoria']} · R$ {buscarUltMov()['valorMov']}\n🏦 {ultMov['banco']} {ultMov['emojiBanco']}</b>'
    else:
        mensagemMenuPrin = f'<b>PENGUIN BOT - MENU PRINCIPAL</b>\nFala meu nobre, seja Bem-vindo!\nSou o PenguinBot 🐧. Do que precisas hoje?\n\n━━━━━━━━━━━━━━\n<b>💰 Patrimônio: R$ {patrimonio}\n💵 Em contas: R$ {saldoPrincipal}\n🐷 Nos cofres: R$ {cofre}</b>\n━━━━━━━━━━━━━━\n\n<b>🕐 Última Movimentação: \n{buscarUltMov()['emojiCategoria']} {buscarUltMov()['categoria']} · R$ {buscarUltMov()['valorMov']}\n🏦 {ultMov['banco']} {ultMov['emojiBanco']}  →  {ultMov['bancoDestino']} {ultMov['emojiBancoDest']}</b>'

    bot.send_message(msg.chat.id, #Informa o chat que o Bot vai enviar a mensagem
                     mensagemMenuPrin, 
                     reply_markup=tecladoMenuPrincipal, #Aplica o teclaod na mensagem
                     parse_mode="HTML") #Faz aceitar marcações HTML

    @bot.callback_query_handler(func=lambda clique: clique.data  == 'manager_banco') #Executa essa função quando o clique for no botao de callback_data = manager_banco
    def gerBancoMenu(clique: types.CallbackQuery): #informa a função que vai ser chamada quando o filtro aceitar o clique
        mes_ano = datetime.now().strftime('%Y-%m') #Formata no formato '2026-11'
        bot.answer_callback_query(clique.id) #Para o carregamento quando o bot receber o clique.id
        tecladoBancoMenu = types.InlineKeyboardMarkup(row_width=2)
        resposta = []

        for banco in listarBancos():
            resposta.append(f"{banco['nomeBanco']} {banco['emojiBanco']}\n💵 Conta : R$ {banco['saldoBanco']}\n🐷 Cofre: R$ {banco['cofrinhoBanco']}\n")

            botaoBanco = types.InlineKeyboardButton(
                f"{banco['nomeBanco']} {banco['emojiBanco']}",
                callback_data=str(banco['bancoID'])
            )
            tecladoBancoMenu.add(botaoBanco) #Faz um for percorrendo cada banco no BD e criando um botao para o mesmo
            #Além disso, adiciona o callback_data como sendo o id do banco, callback_data só aceita TEXTOS

        textoFinal = "\n".join(resposta)


        if (buscarModoEdicao(login)['modoEdicao'] == 0):
            bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - MENU BANCOS</b>\nCOLÔNIA DE CONTAS\n\n━━━━━━━━━━━━━━\n{textoFinal}━━━━━━━━━━━━━━\n\n<b>Dados Mensais:</b>\n✅ Entrada: R$ {round(buscarMovTipoOper(1,mes_ano)['total'],2)}\n❌ Saida: R$ {round(buscarMovTipoOper(0,mes_ano)['total'],2)} \n\nEscolha o banco de sua preferência:",
                             reply_markup=tecladoBancoMenu,
                             parse_mode="HTML")
        elif (buscarModoEdicao(login)['modoEdicao'] == 1):
            bot.edit_message_text(f"<b>PENGUIN BOT - MENU BANCOS</b>\nCOLÔNIA DE CONTAS\n\n━━━━━━━━━━━━━━\n{textoFinal}━━━━━━━━━━━━━━\n\n<b>Dados Mensais:</b>\n✅ Entrada: R$ {round(buscarMovTipoOper(1,mes_ano)['total'],2)}\n❌ Saida: R$ {round(buscarMovTipoOper(0,mes_ano)['total'],2)} \n\nEscolha o banco de sua preferência:",
                             clique.message.chat.id,clique.message.message_id,
                             reply_markup=tecladoBancoMenu,
                             parse_mode="HTML")
        else:
            bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - MENU BANCOS</b>\nCOLÔNIA DE CONTAS\n\n━━━━━━━━━━━━━━\n{textoFinal}━━━━━━━━━━━━━━\n\n<b>Dados Mensais:</b>\n✅ Entrada: R$ {round(buscarMovTipoOper(1,mes_ano)['total'],2)}\n❌ Saida: R$ {round(buscarMovTipoOper(0,mes_ano)['total'],2)} \n\nEscolha o banco de sua preferência:",
                             reply_markup=tecladoBancoMenu,
                             parse_mode="HTML")            
        # ---- MENU GERAL BANCOS -- 
        @bot.callback_query_handler(func=lambda clique: (clique.data.isdigit() or (clique.data.split(':')[-1] == 'backBancoEspec')))
        def menuEspecBanco(clique: types.CallbackQuery):

            bot.answer_callback_query(clique.id)
            mes_ano = datetime.now().strftime('%Y-%m')
            try:
                bancoID = int(clique.data) #Passa o ID do Banco na variavel
            except ValueError:
                bancoID = int(clique.data.split(':')[0])
            saldo = especificarBanco(bancoID)['saldoBanco']
            cofre = especificarBanco(bancoID)['cofrinhoBanco']
            patrimonio = saldo + cofre

            tecladoEspecBanco = types.InlineKeyboardMarkup(row_width=2)

            botaoSaque = types.InlineKeyboardButton(
                "Saque 💵⛔",
                callback_data=f"saque:{bancoID}"
            )

            botaoDeposito = types.InlineKeyboardButton(
                "Depósito 💵❇️",
                callback_data=f"deposito:{bancoID}"
            )

            botaoGuardarDin = types.InlineKeyboardButton(
                "Guardar R$ 🐖❇️",
                callback_data=f"guardardin:{bancoID}"
            )

            botaoResgatarCofre = types.InlineKeyboardButton(
                "Sacar Cofre ⛔🐖",
                callback_data=f"resgatarcofre:{bancoID}"
            )

            botaoTransfBanco = types.InlineKeyboardButton(
                "Transf. Entre Bancos 🏦➡️🏦",
                callback_data=f"transfbanco:{bancoID}"
            )

            tecladoEspecBanco.add(botaoSaque, botaoDeposito,botaoGuardarDin,botaoResgatarCofre,botaoTransfBanco)

            botaoEscolhaBanco = types.InlineKeyboardButton(
                "⬅️ Escolher Banco",
                callback_data="manager_banco"
            )

            tecladoEspecBanco.add(botaoEscolhaBanco)


            if (buscarModoEdicao(login)['modoEdicao'] == 0):
                bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - {especificarBanco(bancoID)['nomeBanco'].upper()} {especificarBanco(bancoID)['emojiBanco']}</b>\n<i>Olá, Seja Bem-vindo ao {especificarBanco(bancoID)['nomeBanco']}!</i>\n\n━━━━━━━━━━━━━━\n<b>💰 Patrimônio: R$ {patrimonio}\n💵 Conta: R$ {saldo}\n🐷 Cofre: R$ {cofre}\n✅ Entrada: R$ {buscarMovTipoOper(1,mes_ano,bancoID)['total']}\n❌ Saida: R$ {round(buscarMovTipoOper(0,mes_ano,bancoID)['total'],2)}\n🕐 Última: {buscarUltMov(bancoID)['emojiCategoria']} {buscarUltMov(bancoID)['categoria']} · R$ {buscarUltMov(bancoID)['valorMov']}</b>\n━━━━━━━━━━━━━━\n\nQual operação deseja realizar?",
                                 reply_markup=tecladoEspecBanco,
                                 parse_mode="HTML")
            elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                bot.edit_message_text(f"<b>PENGUIN BOT - {especificarBanco(bancoID)['nomeBanco'].upper()} {especificarBanco(bancoID)['emojiBanco']}</b>\n<i>Olá, Seja Bem-vindo ao {especificarBanco(bancoID)['nomeBanco']}!</i>\n\n━━━━━━━━━━━━━━\n<b>💰 Patrimônio: R$ {patrimonio}\n💵 Conta: R$ {saldo}\n🐷 Cofre: R$ {cofre}\n✅ Entrada: R$ {buscarMovTipoOper(1,mes_ano,bancoID)['total']}\n❌ Saida: R$ {round(buscarMovTipoOper(0,mes_ano,bancoID)['total'],2)}\n🕐 Última: {buscarUltMov(bancoID)['emojiCategoria']} {buscarUltMov(bancoID)['categoria']} · R$ {buscarUltMov(bancoID)['valorMov']}</b>\n━━━━━━━━━━━━━━\n\nQual operação deseja realizar?",
                                 clique.message.chat.id,clique.message.message_id,
                                 reply_markup=tecladoEspecBanco,
                                 parse_mode="HTML")
            else:
                bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - {especificarBanco(bancoID)['nomeBanco'].upper()} {especificarBanco(bancoID)['emojiBanco']}</b>\n<i>Olá, Seja Bem-vindo ao {especificarBanco(bancoID)['nomeBanco']}!</i>\n\n━━━━━━━━━━━━━━\n<b>💰 Patrimônio: R$ {patrimonio}\n💵 Conta: R$ {saldo}\n🐷 Cofre: R$ {cofre}\n✅ Entrada: R$ {buscarMovTipoOper(1,mes_ano,bancoID)['total']}\n❌ Saida: R$ {round(buscarMovTipoOper(0,mes_ano,bancoID)['total'],2)}\n🕐 Última: {buscarUltMov(bancoID)['emojiCategoria']} {buscarUltMov(bancoID)['categoria']} · R$ {buscarUltMov(bancoID)['valorMov']}</b>\n━━━━━━━━━━━━━━\n\nQual operação deseja realizar?",
                                 reply_markup=tecladoEspecBanco,
                                 parse_mode="HTML")
            

            ## ----- FUNÇÃO SAQUE ----
            @bot.callback_query_handler(func=lambda clique: (clique.data.startswith('saque') or clique.data.split(':')[-1] == 'backCategoriaSaque'))
            def menuCategSaque(clique: types.CallbackQuery):
                
                bot.answer_callback_query(clique.id)
                bancoID = int(clique.data.split(':')[1]) # Manipulação de String, divindo em indice a cada ":" para puxar o id do banco

                tecladoCategSaque = types.InlineKeyboardMarkup(row_width=2)

                botoes = []

                for categ in especificarTipoTransfCateg(0):
                    botaoCateg = types.InlineKeyboardButton(
                        categ['nomeCategoria'],
                        callback_data=f"{categ['categID']}:{bancoID}"
                    )
                    botoes.append(botaoCateg)

                tecladoCategSaque.add(*botoes)

                botaoMenuBancoEspec = types.InlineKeyboardButton(
                    f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                    callback_data=f"{bancoID}:backBancoEspec"
                )

                tecladoCategSaque.add(botaoMenuBancoEspec)

                if (buscarModoEdicao(login)['modoEdicao'] == 0):
                    bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - SAQUE 💵⛔</b>\nEm qual categoria esse gasto entra?",
                                  reply_markup=tecladoCategSaque,
                                  parse_mode="HTML")
                elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                    bot.edit_message_text(f"<b>PENGUIN BOT - SAQUE 💵⛔</b>\nEm qual categoria esse gasto entra?",
                                          clique.message.chat.id,
                                          clique.message.message_id,
                                          reply_markup=tecladoCategSaque,
                                          parse_mode="HTML")
                else:
                    bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - SAQUE 💵⛔</b>\nEm qual categoria esse gasto entra?",
                                  reply_markup=tecladoCategSaque,
                                  parse_mode="HTML")

                @bot.callback_query_handler(func=lambda clique: (clique.data.split(':')[-1] == 'retrySaque' or (especificarCateg(int(clique.data.split(':')[0]))['tipoTransf'] == 0)))
                def digitarValorSaque(clique: types.CallbackQuery):

                    bot.answer_callback_query(clique.id)
                    bancoID = int(clique.data.split(':')[1])
                    categID = int(clique.data.split(':')[0])

                    tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)
                    botaoCategoriaSaque = types.InlineKeyboardButton(
                        "⬅️ Categorias",
                        callback_data=f'{categID}:{bancoID}:backCategoriaSaque'
                    )
                    tecladoNavegacao.add(botaoCategoriaSaque)

                    if (buscarModoEdicao(login)['modoEdicao'] == 0):
                        mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - SAQUE 💵⛔</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoID)['saldoBanco']}</b>\n\nDigite o valor do saque. Ex: 25.50",
                                                parse_mode="HTML",
                                                reply_markup=tecladoNavegacao)
                    elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                        mensagem = bot.edit_message_text(f"<b>PENGUIN BOT - SAQUE 💵⛔</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoID)['saldoBanco']}</b>\n\nDigite o valor do saque. Ex: 25.50",
                                              clique.message.chat.id,
                                              clique.message.message_id,
                                              reply_markup=tecladoNavegacao,
                                              parse_mode="HTML")
                    else:
                        mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - SAQUE 💵⛔</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoID)['saldoBanco']}</b>\n\nDigite o valor do saque. Ex: 25.50",
                                                 parse_mode="HTML", 
                                                 reply_markup=tecladoNavegacao)
                        
                    bot.clear_step_handler_by_chat_id(clique.message.chat.id) #Limpa o passo pendente do usuário sempre que ele clica em Categorias
                    bot.register_next_step_handler(mensagem, processarValorSaque, bancoID, categID)
                    # Registra uma função para processar a próxima mensagem pelo usuário, passa
                    # as variaveis bancoID e categID como parametros

                def processarValorSaque(msg: types.Message, bancoID: int, categID: int):

                    tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)
                    botaoRetry = types.InlineKeyboardButton(
                        "🔄 Tentar novamente",
                        callback_data=f'{categID}:{bancoID}:retrySaque'
                    )
                    botaoBack = types.InlineKeyboardButton(
                        "⬅️ Categorias",
                        callback_data=f'{categID}:{bancoID}:backCategoriaSaque'
                    )

                    botaoMenuBancoEspec = types.InlineKeyboardButton(
                        f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                        callback_data=f"{bancoID}:backBancoEspec"
                    )

                    botaoCategoriaSaque = types.InlineKeyboardButton(
                        "🔄 Realizar Saque novamente",
                        callback_data=f'{categID}:{bancoID}:backCategoriaSaque'
                    )

                    saldoAtual = especificarBanco(bancoID)['saldoBanco']

                    # Tenta converter msg.text para float, se der ValueError significa que é String
                    try:
                        valorSaque = round(float(msg.text.replace(',','.')),2)
                    except ValueError:
                        valorSaque = "0.0"
                    
                    mes_ano = datetime.now().strftime('%Y-%m')

                    if (type(valorSaque) is str):
                        tecladoNavegacao.add(botaoRetry, botaoBack)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA NO SAQUE 💵⛔</b>\n\n<b>Valor: R$ {valorSaque}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Saque deve ser somente números</i></b>",
                                        parse_mode="HTML",
                                        reply_markup=tecladoNavegacao)
                    elif (valorSaque > saldoAtual):
                        tecladoNavegacao.add(botaoRetry, botaoBack)
                        bot.send_message(msg.chat.id,f'<b>PENGUIN BOT - FALHA NO SAQUE 💵⛔</b>\n\n<b>Valor: R$ {valorSaque}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Faltam R$ {valorSaque - saldoAtual} para realização do Saque</i></b>',
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)
                    elif (valorSaque <= 0):
                        tecladoNavegacao.add(botaoRetry, botaoBack)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA NO SAQUE 💵⛔</b>\n\n<b>Valor: R$ {valorSaque}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Saque não pode ser menor ou igual a 0</i></b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)  
                    else:
                        tecladoNavegacao.add(botaoCategoriaSaque,botaoMenuBancoEspec)
                        saqueBanco(valorSaque,bancoID, categID)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - SAQUE REALIZADO 💵⛔</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}  ·  R$ {valorSaque}\n{especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}: R$ {saldoAtual:.2f} → R$ {especificarBanco(bancoID)['saldoBanco']:.2f}\n\n{especificarCateg(categID)['emojiCategoria']} {especificarCateg(categID)['nomeCategoria']} este mês: R$ {buscarCategDep(categID, mes_ano,bancoID)['total']:.2f}</b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)

            ## ----- FUNÇÃO DEPOSITO ----
            @bot.callback_query_handler(func=lambda clique: (clique.data.startswith('deposito') or clique.data.split(':')[-1] == 'backCategoriaDeposito'))    
            def menuCategDepos(clique: types.CallbackQuery):
                bot.answer_callback_query(clique.id) 
                bancoID = int(clique.data.split(':')[1])

                tecladoCategDepos = types.InlineKeyboardMarkup(row_width=3)

                botoes = []

                for categoria in especificarTipoTransfCateg(1):
                    botaoCateg = types.InlineKeyboardButton(
                        f"{categoria['nomeCategoria']}",
                        callback_data=f"{categoria['categID']}:{bancoID}"
                    )
                    botoes.append(botaoCateg)

                tecladoCategDepos.add(*botoes)

                botaoMenuBancoEspec = types.InlineKeyboardButton(
                        f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                        callback_data=f"{bancoID}:backBancoEspec"
                    )
                
                tecladoCategDepos.add(botaoMenuBancoEspec)

                if (buscarModoEdicao(login)['modoEdicao'] == 0):
                    bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - DEPÓSITO 💵❇️</b>\nEm qual categoria esse depósito entra?",
                                     parse_mode="HTML",
                                     reply_markup=tecladoCategDepos)
                elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                    bot.edit_message_text(f"<b>PENGUIN BOT - DEPÓSITO 💵❇️</b>\nEm qual categoria esse depósito entra?",
                                          clique.message.chat.id,
                                          clique.message.message_id,
                                          parse_mode="HTML",
                                          reply_markup=tecladoCategDepos)
                else:
                    bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - DEPÓSITO 💵❇️</b>\nEm qual categoria esse depósito entra?",
                                        parse_mode="HTML",
                                        reply_markup=tecladoCategDepos)
                @bot.callback_query_handler(func=lambda clique: int(especificarCateg(clique.data.split(':')[0])['tipoTransf']) == 1)
                def digitarValorDepSald(clique: types.CallbackQuery):
                    tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)

                    bot.answer_callback_query(clique.id)
                    bancoID = int(clique.data.split(':')[1])
                    categID = int(clique.data.split(':')[0])

                    botaoCategoriaDeposito = types.InlineKeyboardButton(
                        "⬅️ Categorias",
                        callback_data=f"{categID}:{bancoID}:backCategoriaDeposito"
                    )

                    tecladoNavegacao.add(botaoCategoriaDeposito)
                    if (buscarModoEdicao(login)['modoEdicao'] == 0):
                        mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - DEPÓSITO 💵❇️</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}\n💵 Saldo Atual: R$ {especificarBanco(bancoID)['saldoBanco']}\n🐷 Cofre: R$ {especificarBanco(bancoID)['cofrinhoBanco']}</b>\n\nDigite o valor do depósito. Ex: 25,50",
                                                    parse_mode="HTML",
                                                    reply_markup=tecladoNavegacao)
                    elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                        mensagem = bot.edit_message_text(f"<b>PENGUIN BOT - DEPÓSITO 💵❇️</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}\n💵 Saldo Atual: R$ {especificarBanco(bancoID)['saldoBanco']}\n🐷 Cofre: R$ {especificarBanco(bancoID)['cofrinhoBanco']}</b>\n\nDigite o valor do depósito. Ex: 25,50",
                                                         clique.message.chat.id,
                                                         clique.message.message_id,
                                                         parse_mode="HTML",
                                                         reply_markup=tecladoNavegacao)
                    else:
                        mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - DEPÓSITO 💵❇️</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}\n💵 Saldo Atual: R$ {especificarBanco(bancoID)['saldoBanco']}\n🐷 Cofre: R$ {especificarBanco(bancoID)['cofrinhoBanco']}</b>\n\nDigite o valor do depósito. Ex: 25,50",
                                                    parse_mode="HTML",
                                                    reply_markup=tecladoNavegacao)
                    bot.clear_step_handler_by_chat_id(clique.message.chat.id)
                    bot.register_next_step_handler(mensagem, processarValorDepSald, bancoID, categID)
                def processarValorDepSald(msg: types.Message, bancoID: int, categID: int):
                    tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)

                    mes_ano = datetime.now().strftime('%Y-%m')
                    saldoAtual = especificarBanco(bancoID)['saldoBanco']
                    cofreAtual = especificarBanco(bancoID)['cofrinhoBanco']

                    botaoRetry = types.InlineKeyboardButton(
                        "🔄 Tentar novamente",
                        callback_data=f"{categID}:{bancoID}:retryDeposito"
                    )

                    botaoCateg = types.InlineKeyboardButton(
                        "⬅️ Categorias",
                        callback_data=f"{categID}:{bancoID}:backCategoriaDeposito"
                    )

                    botaoMenuBancoEspec = types.InlineKeyboardButton(
                        f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                        callback_data=f"{bancoID}:backBancoEspec"
                    )

                    botaoCategoriaDeposito = types.InlineKeyboardButton(
                        "🔄 Realizar Depósito novamente",
                        callback_data=f'{categID}:{bancoID}:backCategoriaDeposito'
                    )

                    try:
                        valorDep = round(float(msg.text.replace(',','.')),2)
                    except ValueError:
                        valorDep = '0.0'

                    if (type(valorDep) is str):
                        tecladoNavegacao.add(botaoRetry,botaoCateg)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA NO DEPÓSITO 💵❇️</b>\n\n<b>Valor: R$ {valorDep}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito deve ser somente números</i></b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)
                    elif (valorDep <= 0):
                        tecladoNavegacao.add(botaoRetry,botaoCateg)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA NO DEPÓSITO 💵❇️</b>\n\n<b>Valor: R$ {valorDep}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito não pode ser menor ou igual a 0</i></b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)
                    else:
                        tecladoNavegacao.add(botaoCategoriaDeposito,botaoMenuBancoEspec)
                        depositoBanco(valorDep, bancoID, categID)
                        if categID == 11:
                            bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - DEPÓSITO REALIZADO 💵❇️</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}  ·  R$ {valorDep}\n{especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}: R$ {saldoAtual} → R$ {especificarBanco(bancoID)['saldoBanco']}\n\n{especificarCateg(categID)['emojiCategoria']} Depositado no {especificarCateg(categID)['nomeCategoria']} este mês: R$ {buscarCategDep(categID,mes_ano,bancoID)['total']}</b>",
                                        parse_mode="HTML",
                                        reply_markup=tecladoNavegacao)
                        elif categID == 12:
                            bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - DEPÓSITO REALIZADO 💵❇️</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}  ·  R$ {valorDep}\n{especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}: R$ {cofreAtual} → R$ {especificarBanco(bancoID)['cofrinhoBanco']}\n\n{especificarCateg(categID)['emojiCategoria']} Depositado no {especificarCateg(categID)['nomeCategoria']} este mês: R$ {buscarCategDep(categID,mes_ano,bancoID,8)['total']}</b>",
                                        parse_mode="HTML",
                                        reply_markup=tecladoNavegacao)

            ## ----- FUNÇÃO GUARDAR DINHEIRO ----
            @bot.callback_query_handler(func=lambda clique: (clique.data.startswith('guardardin') or clique.data.split(':')[-1] == 'backGuardarDinheiro'))
            def digitarValorGuardar(clique: types.CallbackQuery):
                tecladoMenuVoltar = types.InlineKeyboardMarkup(row_width=1)

                bot.answer_callback_query(clique.id)
                categID = 8 #Categoria de Guardar Dinheiro
                bancoID = int(clique.data.split(':')[1])
                saldoDisponivel = especificarBanco(bancoID)['saldoBanco']
                cofreDisponivel = especificarBanco(bancoID)['cofrinhoBanco']

                botaoMenuBancoEspec = types.InlineKeyboardButton(
                        f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                        callback_data=f"{bancoID}:backBancoEspec"
                    )

                tecladoMenuVoltar.add(botaoMenuBancoEspec)

                if (buscarModoEdicao(login)['modoEdicao'] == 0):
                    mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - GUARDAR R$ 🐖❇️</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} 🐖❇️\n💵 Saldo Atual: R$ {saldoDisponivel}\n🐷 Cofre: R$ {cofreDisponivel}</b>\n\nDigite o valor do investimento. Ex: 25,50",
                                                parse_mode="HTML",
                                                reply_markup=tecladoMenuVoltar)
                elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                    mensagem = bot.edit_message_text(f"<b>PENGUIN BOT - GUARDAR R$ 🐖❇️</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} 🐖❇️\n💵 Saldo Atual: R$ {saldoDisponivel}\n🐷 Cofre: R$ {cofreDisponivel}</b>\n\nDigite o valor do investimento. Ex: 25,50",
                                                     clique.message.chat.id,
                                                     clique.message.message_id,
                                                     parse_mode="HTML",
                                                     reply_markup=tecladoMenuVoltar)
                else:
                    mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - GUARDAR R$ 🐖❇️</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} 🐖❇️\n💵 Saldo Atual: R$ {saldoDisponivel}\n🐷 Cofre: R$ {cofreDisponivel}</b>\n\nDigite o valor do investimento. Ex: 25,50",
                                                parse_mode="HTML",
                                                reply_markup=tecladoMenuVoltar)

                bot.clear_step_handler_by_chat_id(clique.message.chat.id)
                bot.register_next_step_handler(mensagem,processarValorGuardar,bancoID, categID)

            def processarValorGuardar(msg: types.Message, bancoID: int, categID: int):
                tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)

                botaoRetry = types.InlineKeyboardButton(
                    "🔄 Tentar novamente",
                    callback_data=f"{categID}:{bancoID}:backGuardarDinheiro"
                )

                botaoMenuBancoEspec = types.InlineKeyboardButton(
                    f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                    callback_data=f"{bancoID}:backBancoEspec"
                )

                botaoRetrySucess = types.InlineKeyboardButton(
                    "🔄 Guardar Dinheiro novamente",
                    callback_data=f"{categID}:{bancoID}:backGuardarDinheiro"
                )

                try:
                    valorGuardar = round(float(msg.text.replace(',','.')),2)
                except ValueError:
                    valorGuardar = "0.0"
                    
                mes_ano = datetime.now().strftime('%Y-%m')
                saldoAtual = especificarBanco(bancoID)['saldoBanco']
                cofreAtual = especificarBanco(bancoID)['cofrinhoBanco']

                if (type(valorGuardar) is str):
                    tecladoNavegacao.add(botaoRetry,botaoMenuBancoEspec)
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA AO GUARDAR R$ 🐖❇️</b>\n\n<b>Valor: R$ {valorGuardar}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito deve ser somente números</i></b>",
                                     parse_mode="HTML",
                                     reply_markup=tecladoNavegacao)
                elif (valorGuardar > saldoAtual):
                    tecladoNavegacao.add(botaoRetry,botaoMenuBancoEspec)
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA AO GUARDAR R$ 🐖❇️</b>\n\n<b>Valor: R$ {valorGuardar}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Faltam R$ {round((valorGuardar - saldoAtual),2)} para realização do Depósito</i></b>",
                                     parse_mode="HTML",
                                     reply_markup=tecladoNavegacao)
                elif (valorGuardar <= 0):
                    tecladoNavegacao.add(botaoRetry,botaoMenuBancoEspec)
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA AO GUARDAR R$ 🐖❇️</b>\n\n<b>Valor: R$ {valorGuardar}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito não pode ser menor ou igual a 0</i></b>",
                                     parse_mode="HTML",
                                     reply_markup=tecladoNavegacao)
                else:
                    tecladoNavegacao.add(botaoRetrySucess,botaoMenuBancoEspec)
                    guardarDinheiro(valorGuardar,bancoID, categID)
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - GUARDAR R$ 🐖❇️</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} 🐖❇️  ·  R$ {valorGuardar}\nSaldo ⛔ : R$ {round(saldoAtual,2)} → R$ {round(especificarBanco(bancoID)['saldoBanco'],2)}\nCofre ✅ : R$ {round(cofreAtual,2)} → R$ {round(especificarBanco(bancoID)['cofrinhoBanco'],2)}\n\n🐷 Depositado no Porquinho este mês: R$ {round(buscarCategDep(categID,mes_ano,bancoID,12)['total'],2)}</b>",
                                     parse_mode="HTML",
                                     reply_markup=tecladoNavegacao)

            ## ----- FUNÇÃO RESGATAR DINHEIRO ----
            @bot.callback_query_handler(func=lambda clique: (clique.data.startswith('resgatarcofre') or clique.data.split(':')[-1] == 'backResgatarDinheiro'))
            def digitarValorResgatar(clique:types.CallbackQuery):
                tecladoMenuVoltar = types.InlineKeyboardMarkup(row_width=1)

                bot.answer_callback_query(clique.id)
                bancoID = int(clique.data.split(':')[1])
                categID = 10
                saldoDisponivel = especificarBanco(bancoID)['saldoBanco']
                cofreDisponivel = especificarBanco(bancoID)['cofrinhoBanco']

                botaoMenuBancoEspec = types.InlineKeyboardButton(
                        f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                        callback_data=f"{bancoID}:backBancoEspec"
                    )

                tecladoMenuVoltar.add(botaoMenuBancoEspec)

                if (buscarModoEdicao(login)['modoEdicao'] == 0):
                    mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - SACAR COFRE ⛔🐖</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} ⛔🐖\n💵 Saldo Atual: R$ {saldoDisponivel}\n🐷 Cofre: R$ {cofreDisponivel}</b>\n\nDigite o valor do saque. Ex: 25,50",
                                                parse_mode="HTML",
                                                reply_markup=tecladoMenuVoltar)
                elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                    mensagem = bot.edit_message_text(f"<b>PENGUIN BOT - SACAR COFRE ⛔🐖</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} ⛔🐖\n💵 Saldo Atual: R$ {saldoDisponivel}\n🐷 Cofre: R$ {cofreDisponivel}</b>\n\nDigite o valor do saque. Ex: 25,50",
                                                     clique.message.chat.id,
                                                     clique.message.message_id,
                                                     parse_mode="HTML",
                                                     reply_markup=tecladoMenuVoltar)
                else:
                    mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - SACAR COFRE ⛔🐖</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} ⛔🐖\n💵 Saldo Atual: R$ {saldoDisponivel}\n🐷 Cofre: R$ {cofreDisponivel}</b>\n\nDigite o valor do saque. Ex: 25,50",
                                                parse_mode="HTML",
                                                reply_markup=tecladoMenuVoltar)

                bot.clear_step_handler_by_chat_id(clique.message.chat.id)
                bot.register_next_step_handler(mensagem, processarValorResgatar, bancoID, categID)

            def processarValorResgatar(msg: types.Message, bancoID: int, categID: int):
                tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)

                try:
                    valorResgatado = round(float(msg.text.replace(',','.')),2)
                except ValueError:
                    valorResgatado = "0.0"

                botaoRetry = types.InlineKeyboardButton(
                    "🔄 Tentar novamente",
                    callback_data=f"{categID}:{bancoID}:backResgatarDinheiro"
                )

                botaoMenuBancoEspec = types.InlineKeyboardButton(
                        f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                        callback_data=f"{bancoID}:backBancoEspec"
                    )

                botaoRetrySucess = types.InlineKeyboardButton(
                    "🔄 Resgatar Dinheiro novamente",
                    callback_data=f"{categID}:{bancoID}:backResgatarDinheiro"
                )

                mes_ano = datetime.now().strftime('%Y-%m')
                saldoAtual = especificarBanco(bancoID)['saldoBanco']
                cofreAtual = especificarBanco(bancoID)['cofrinhoBanco']

                if (type(valorResgatado) is str):
                    tecladoNavegacao.add(botaoRetry,botaoMenuBancoEspec)
                    bot.send_message(msg.chat.id, f"<b>PENGUIN BOT - FALHA AO RESGATAR ⛔🐖</b>\n\n<b>Valor: R$ {valorResgatado}\n🐖 Porquinho: R$ {cofreAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito deve ser somente números</i></b>",
                                     parse_mode="HTML",
                                     reply_markup=tecladoNavegacao)
                elif (valorResgatado > cofreAtual):
                    tecladoNavegacao.add(botaoRetry,botaoMenuBancoEspec)
                    bot.send_message(msg.chat.id, f"<b>PENGUIN BOT - FALHA AO RESGATAR ⛔🐖</b>\n\n<b>Valor: R$ {valorResgatado}\n🐖 Porquinho: R$ {cofreAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Faltam R$ {valorResgatado - cofreAtual} para realização do Saque</i></b>",
                                     parse_mode="HTML",
                                     reply_markup=tecladoNavegacao)
                elif (valorResgatado <= 0):
                    tecladoNavegacao.add(botaoRetry,botaoMenuBancoEspec)
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA AO RESGATAR ⛔🐖</b>\n\n<b>Valor: R$ {valorResgatado}\n🐖 Porquinho: R$ {cofreAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito não pode ser menor ou igual a 0</i></b>",
                                     parse_mode="HTML",
                                     reply_markup=tecladoNavegacao)
                else:
                    tecladoNavegacao.add(botaoRetrySucess,botaoMenuBancoEspec)
                    sacarCofre(valorResgatado,bancoID)
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - SACAR COFRE ⛔🐖</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} ⛔🐖  ·  R$ {valorResgatado}\nSaldo ✅ : R$ {saldoAtual} → R$ {especificarBanco(bancoID)['saldoBanco']}\nCofre ⛔ : R$ {cofreAtual} → R$ {especificarBanco(bancoID)['cofrinhoBanco']}\n\n🐷 Resgatado no Cofre este mês: R$ {buscarCategDep(categID,mes_ano,bancoID)['total']}</b>",
                                     parse_mode="HTML",
                                     reply_markup=tecladoNavegacao)

            ## ----- FUNÇÃO TRANSF. ENTRE BANCOS ----
            @bot.callback_query_handler(func=lambda clique: (clique.data.startswith('transfbanco') or clique.data.split(':')[-1] == 'backCategTransfBanco'))
            def menuBancoDisp(clique: types.CallbackQuery):
                bot.answer_callback_query(clique.id)
                tecladoBancosDisp = types.InlineKeyboardMarkup(row_width=2)
                bancoID = int(clique.data.split(':')[1])
                categID = 9
                bancosDisp = listarBancosExcept(bancoID)

                for banco in bancosDisp:
                    botao = types.InlineKeyboardButton(
                        f'{banco['nomeBanco']} {banco['emojiBanco']}',
                        callback_data=f'{categID}:{banco['bancoID']}:{bancoID}'
                    )
                    tecladoBancosDisp.add(botao)

                botaoMenuBancoEspec = types.InlineKeyboardButton(
                        f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                        callback_data=f"{bancoID}:backBancoEspec"
                    )

                tecladoBancosDisp.add(botaoMenuBancoEspec)

                if (buscarModoEdicao(login)['modoEdicao'] == 0):
                    bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Origem: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoID)['saldoBanco']}\n\n</b>Escolha o banco remetente.",
                                     parse_mode="HTML",
                                     reply_markup=tecladoBancosDisp)
                elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                    bot.edit_message_text(f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Origem: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoID)['saldoBanco']}\n\n</b>Escolha o banco remetente.",
                                          clique.message.chat.id,
                                          clique.message.message_id,
                                          parse_mode="HTML",
                                          reply_markup=tecladoBancosDisp)
                else:
                    bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Origem: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoID)['saldoBanco']}\n\n</b>Escolha o banco remetente.",
                                     parse_mode="HTML",
                                     reply_markup=tecladoBancosDisp)

                @bot.callback_query_handler(func=lambda clique: (int(especificarCateg(int(clique.data.split(':')[0]))['tipoTransf']) == 4 or clique.data.split(':')[-1] == 'backValorTransf'))
                def digitarValorTransf(clique: types.CallbackQuery):
                    tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)

                    bot.answer_callback_query(clique.id)
                    bancoOrigem = int(clique.data.split(':')[2])
                    bancoDestino = int(clique.data.split(':')[1])
                    categID = int(clique.data.split(':')[0])

                    botaoCategTransfBanco = types.InlineKeyboardButton(
                        "⬅️ Escolher Banco Destino",
                        callback_data=f"{categID}:{bancoID}:backCategTransfBanco"
                    )

                    tecladoNavegacao.add(botaoCategTransfBanco)


                    if (buscarModoEdicao(login)['modoEdicao'] == 0):
                        mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Origem: {especificarBanco(bancoOrigem)['nomeBanco']} {especificarBanco(bancoOrigem)['emojiBanco']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoOrigem)['saldoBanco']}\n\nDestino: {especificarBanco(bancoDestino)['nomeBanco']} {especificarBanco(bancoDestino)['emojiBanco']}\n💵 Saldo Atual: R$ {especificarBanco(bancoDestino)['saldoBanco']}\n━━━━━━━━━━━━━━\nCategoria: {especificarCateg(categID)['nomeCategoria']} 🏦➡️🏦</b>\n\nDigite o valor que deseja transferir. Ex: 25,50",
                                                    parse_mode="HTML",
                                                    reply_markup=tecladoNavegacao)
                    elif (buscarModoEdicao(login)['modoEdicao'] == 1):
                        mensagem = bot.edit_message_text(f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Origem: {especificarBanco(bancoOrigem)['nomeBanco']} {especificarBanco(bancoOrigem)['emojiBanco']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoOrigem)['saldoBanco']}\n\nDestino: {especificarBanco(bancoDestino)['nomeBanco']} {especificarBanco(bancoDestino)['emojiBanco']}\n💵 Saldo Atual: R$ {especificarBanco(bancoDestino)['saldoBanco']}\n━━━━━━━━━━━━━━\nCategoria: {especificarCateg(categID)['nomeCategoria']} 🏦➡️🏦</b>\n\nDigite o valor que deseja transferir. Ex: 25,50",
                                                         clique.message.chat.id,
                                                         clique.message.message_id,
                                                         parse_mode="HTML",
                                                         reply_markup=tecladoNavegacao)
                    else:
                        mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Origem: {especificarBanco(bancoOrigem)['nomeBanco']} {especificarBanco(bancoOrigem)['emojiBanco']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoOrigem)['saldoBanco']}\n\nDestino: {especificarBanco(bancoDestino)['nomeBanco']} {especificarBanco(bancoDestino)['emojiBanco']}\n💵 Saldo Atual: R$ {especificarBanco(bancoDestino)['saldoBanco']}\n━━━━━━━━━━━━━━\nCategoria: {especificarCateg(categID)['nomeCategoria']} 🏦➡️🏦</b>\n\nDigite o valor que deseja transferir. Ex: 25,50",
                                                    parse_mode="HTML",
                                                    reply_markup=tecladoNavegacao)

                    bot.clear_step_handler_by_chat_id(clique.message.chat.id)
                    bot.register_next_step_handler(mensagem, processarValorTransf, bancoOrigem, bancoDestino, categID)

                def processarValorTransf(msg: types.Message, bancoOrigem: int, bancoDestino: int, categID: int):
                    tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)
                    
                    try:
                        valorTransf = round(float(msg.text.replace(',','.')),2)
                    except ValueError:
                        valorTransf = "0.0"

                    botaoRetry = types.InlineKeyboardButton(
                        "🔄 Tentar Novamente",
                        callback_data=f"{categID}:{bancoDestino}:{bancoOrigem}:backValorTransf"
                    )

                    botaoCategTransfBanco = types.InlineKeyboardButton(
                        "⬅️ Escolher Banco Destino",
                        callback_data=f"{categID}:{bancoID}:backCategTransfBanco"
                    )

                    botaoRetrySucess = types.InlineKeyboardButton(
                        "🔄 Transf. Banco novamente",
                        callback_data=f"{categID}:{bancoID}:backCategTransfBanco"
                    )

                    botaoMenuBancoEspec = types.InlineKeyboardButton(
                        f"⬅️ Menu {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}",
                        callback_data=f"{bancoID}:backBancoEspec"
                    )

                    mes_ano = datetime.now().strftime('%Y-%m')
                    saldoAtualOrigem = especificarBanco(bancoOrigem)['saldoBanco']
                    saldoAtualDestino = especificarBanco(bancoDestino)['saldoBanco']

                    if (type(valorTransf) is str):
                        tecladoNavegacao.add(botaoRetry, botaoCategTransfBanco)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Valor: R$ {valorTransf}\n💵 Conta: R$ {saldoAtualOrigem}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito deve ser somente números</i></b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)
                    elif (valorTransf > saldoAtualOrigem):
                        tecladoNavegacao.add(botaoRetry, botaoCategTransfBanco)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Valor: R$ {valorTransf}\n💵 Conta: R$ {saldoAtualOrigem}\n━━━━━━━━━━━━━━\n<i>⚠️ Faltam R$ {valorTransf - saldoAtualOrigem} para realização do Saque</i></b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)
                    elif (valorTransf <= 0):
                        tecladoNavegacao.add(botaoRetry, botaoCategTransfBanco)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Valor: R$ {valorTransf}\n💵 Conta: R$ {saldoAtualOrigem}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito não pode ser menor ou igual a 0</i></b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)
                    else:
                        tecladoNavegacao.add(botaoRetrySucess, botaoMenuBancoEspec)
                        transfBanco(valorTransf, bancoOrigem, bancoDestino, categID)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} 🏦➡️🏦  ·  R$ {valorTransf}\n{especificarBanco(bancoOrigem)['nomeBanco']} {especificarBanco(bancoOrigem)['emojiBanco']}: R$ {saldoAtualOrigem} → R$ {especificarBanco(bancoOrigem)['saldoBanco']}  ❌\n{especificarBanco(bancoDestino)['nomeBanco']} {especificarBanco(bancoDestino)['emojiBanco']}: R$ {saldoAtualDestino} → R$ {especificarBanco(bancoDestino)['saldoBanco']}  ✅\n\n{especificarBanco(bancoOrigem)['emojiBanco']} {especificarBanco(bancoOrigem)['nomeBanco']} transferiu este mês: R$ {buscarCategDep(categID,mes_ano,bancoOrigem)['total']}</b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)

bot.infinity_polling()
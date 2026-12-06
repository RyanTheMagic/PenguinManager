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
from Model.buscarUltMov import buscarUltMov
from Model.especificarBanco import especificarBanco
from Model.especificarTipoTransfCateg import especificarTipoTransfCateg
from Model.especificarCateg import especificarCateg
from Model.buscarMovTipoOper import buscarMovTipoOper
from Model.buscarCategMes import buscarCategMes
from Model.buscarCategMes import buscarCategDep


load_dotenv()

bot = telebot.TeleBot(os.getenv("tokenAPI"))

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


        bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - MENU BANCOS</b>\nCOLÔNIA DE CONTAS\n\n━━━━━━━━━━━━━━\n{textoFinal}━━━━━━━━━━━━━━\n\n<b>Dados Mensais:</b>\n✅ Entrada: R$ {round(buscarMovTipoOper(1,mes_ano)['total'],2)}\n❌ Saida: R$ {round(buscarMovTipoOper(0,mes_ano)['total'],2)} \n\nEscolha o banco de sua preferência:",
                         reply_markup=tecladoBancoMenu,
                         parse_mode="HTML")
        # ---- MENU GERAL BANCOS -- 
        @bot.callback_query_handler(func=lambda clique: clique.data.isdigit())
        def menuEspecBanco(clique: types.CallbackQuery):
            bot.answer_callback_query(clique.id)
            mes_ano = datetime.now().strftime('%Y-%m')
            bancoID = int(clique.data) #Passa o ID do Banco na variavel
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

                bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - SAQUE 💵⛔</b>\nEm qual categoria esse gasto entra?",
                                reply_markup=tecladoCategSaque,
                                parse_mode="HTML")

                @bot.callback_query_handler(func=lambda clique: (clique.data.split(':')[-1] == 'retrySaque' or (especificarCateg(int(clique.data.split(':')[0]))['tipoTransf'] == 0)))
                def digitarValorSaque(clique: types.CallbackQuery):

                    bot.answer_callback_query(clique.id)
                    bancoID = int(clique.data.split(':')[1])
                    categID = int(clique.data.split(':')[0])

                    tecladoNavegacao = types.InlineKeyboardMarkup(row_width=1)
                    botaoBack = types.InlineKeyboardButton(
                        "⬅️ Categorias",
                        callback_data=f'{categID}:{bancoID}:backCategoriaSaque'
                    )
                    tecladoNavegacao.add(botaoBack)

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
                    tecladoNavegacao.add(botaoRetry, botaoBack)

                    saldoAtual = especificarBanco(bancoID)['saldoBanco']

                    # Tenta converter msg.text para float, se der ValueError significa que é String
                    try:
                        valorSaque = round(float(msg.text.replace(',','.')),2)
                    except ValueError:
                        valorSaque = "0.0"
                    
                    mes_ano = datetime.now().strftime('%Y-%m')

                    if (type(valorSaque) is str):
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA NO SAQUE 💵⛔</b>\n\n<b>Valor: R$ {valorSaque}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Saque deve ser somente números</i></b>",
                                        parse_mode="HTML",
                                        reply_markup=tecladoNavegacao)  
                    elif (valorSaque > saldoAtual):
                        bot.send_message(msg.chat.id,f'<b>PENGUIN BOT - FALHA NO SAQUE 💵⛔</b>\n\n<b>Valor: R$ {valorSaque}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Faltam R$ {valorSaque - saldoAtual} para realização do Saque</i></b>',
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)
                    elif (valorSaque <= 0):
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA NO SAQUE 💵⛔</b>\n\n<b>Valor: R$ {valorSaque}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Saque não pode ser menor ou igual a 0</i></b>",
                                         parse_mode="HTML",
                                         reply_markup=tecladoNavegacao)  
                    else:
                        saqueBanco(valorSaque,bancoID, categID)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - SAQUE REALIZADO 💵⛔</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}  ·  R$ {valorSaque}\n{especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}: R$ {saldoAtual:.2f} → R$ {especificarBanco(bancoID)['saldoBanco']:.2f}\n\n{especificarCateg(categID)['emojiCategoria']} {especificarCateg(categID)['nomeCategoria']} este mês: R$ {buscarCategDep(categID, mes_ano,bancoID)['total']:.2f}</b>",
                                         parse_mode="HTML")

            ## ----- FUNÇÃO DEPOSITO ----
            @bot.callback_query_handler(func=lambda clique: clique.data.startswith('deposito'))    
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

                bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - DEPÓSITO 💵❇️</b>\nEm qual categoria esse depósito entra?",
                                 parse_mode="HTML",
                                 reply_markup=tecladoCategDepos)

                @bot.callback_query_handler(func=lambda clique: int(especificarCateg(clique.data.split(':')[0])['tipoTransf']) == 1)
                def digitarValorDepSald(clique: types.CallbackQuery):
                    bot.answer_callback_query(clique.id)
                    bancoID = int(clique.data.split(':')[1])
                    categID = int(clique.data.split(':')[0])

                    mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - DEPÓSITO 💵❇️</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}\n💵 Saldo Atual: R$ {especificarBanco(bancoID)['saldoBanco']}\n🐷 Cofre: R$ {especificarBanco(bancoID)['cofrinhoBanco']}</b>\n\nDigite o valor do depósito. Ex: 25,50",
                                                parse_mode="HTML")

                    bot.register_next_step_handler(mensagem, processarValorDepSald, bancoID, categID)
                def processarValorDepSald(msg: types.Message, bancoID: int, categID: int):
                    mes_ano = datetime.now().strftime('%Y-%m')
                    saldoAtual = especificarBanco(bancoID)['saldoBanco']
                    cofreAtual = especificarBanco(bancoID)['cofrinhoBanco']
                    valorDep = float(msg.text)

                    if (valorDep <= 0):
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA NO DEPÓSITO 💵❇️</b>\n\n<b>Valor: R$ {valorDep}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito não pode ser menor ou igual a 0</i></b>",
                                         parse_mode="HTML")
                    else:
                        depositoBanco(valorDep, bancoID, categID)
                        if categID == 11:
                            bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - DEPÓSITO REALIZADO 💵❇️</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}  ·  R$ {valorDep}\n{especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}: R$ {saldoAtual} → R$ {especificarBanco(bancoID)['saldoBanco']}\n\n{especificarCateg(categID)['emojiCategoria']} Depositado no {especificarCateg(categID)['nomeCategoria']} este mês: R$ {buscarCategDep(categID,mes_ano,bancoID)['total']}</b>",
                                        parse_mode="HTML")
                        elif categID == 12:
                            bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - DEPÓSITO REALIZADO 💵❇️</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} {especificarCateg(categID)['emojiCategoria']}  ·  R$ {valorDep}\n{especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}: R$ {cofreAtual} → R$ {especificarBanco(bancoID)['cofrinhoBanco']}\n\n{especificarCateg(categID)['emojiCategoria']} Depositado no {especificarCateg(categID)['nomeCategoria']} este mês: R$ {buscarCategDep(categID,mes_ano,bancoID,8)['total']}</b>",
                                                                    parse_mode="HTML")

            ## ----- FUNÇÃO GUARDAR DINHEIRO ----
            @bot.callback_query_handler(func=lambda clique: clique.data.startswith('guardardin'))
            def digitarValorGuardar(clique: types.CallbackQuery):
                bot.answer_callback_query(clique.id)
                categID = 8 #Categoria de Guardar Dinheiro
                bancoID = int(clique.data.split(':')[1])
                saldoDisponivel = especificarBanco(bancoID)['saldoBanco']
                cofreDisponivel = especificarBanco(bancoID)['cofrinhoBanco']

                mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - GUARDAR R$ 🐖❇️</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} 🐖❇️\n💵 Saldo Atual: R$ {saldoDisponivel}\n🐷 Cofre: R$ {cofreDisponivel}</b>\n\nDigite o valor do investimento. Ex: 25,50",
                                            parse_mode="HTML")

                bot.register_next_step_handler(mensagem,processarValorGuardar,bancoID, categID)

            def processarValorGuardar(msg: types.Message, bancoID: int, categID: int):
                valorGuardar = float(msg.text)
                mes_ano = datetime.now().strftime('%Y-%m')
                saldoAtual = especificarBanco(bancoID)['saldoBanco']
                cofreAtual = especificarBanco(bancoID)['cofrinhoBanco']

                if (valorGuardar > saldoAtual):
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA AO GUARDAR R$ 🐖❇️</b>\n\n<b>Valor: R$ {valorGuardar}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Faltam R$ {valorGuardar - saldoAtual} para realização do Depósito</i></b>",
                                     parse_mode="HTML")
                elif (valorGuardar <= 0):
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA AO GUARDAR R$ 🐖❇️</b>\n\n<b>Valor: R$ {valorGuardar}\n💵 Conta: R$ {saldoAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito não pode ser menor ou igual a 0</i></b>",
                                     parse_mode="HTML")
                else:
                    guardarDinheiro(valorGuardar,bancoID, categID)
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - GUARDAR R$ 🐖❇️</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} 🐖❇️  ·  R$ {valorGuardar}\nSaldo ⛔ : R$ {saldoAtual} → R$ {especificarBanco(bancoID)['saldoBanco']}\nCofre ✅ : R$ {cofreAtual} → R$ {especificarBanco(bancoID)['cofrinhoBanco']}\n\n🐷 Depositado no Porquinho este mês: R$ {buscarCategDep(categID,mes_ano,bancoID,12)['total']}</b>",
                                                         parse_mode="HTML")

            ## ----- FUNÇÃO RESGATAR DINHEIRO ----
            @bot.callback_query_handler(func=lambda clique: clique.data.startswith('resgatarcofre'))
            def digitarValorResgatar(clique:types.CallbackQuery):
                bot.answer_callback_query(clique.id)
                bancoID = int(clique.data.split(':')[1])
                categID = 10
                saldoDisponivel = especificarBanco(bancoID)['saldoBanco']
                cofreDisponivel = especificarBanco(bancoID)['cofrinhoBanco']

                mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - SACAR COFRE ⛔🐖</b>\n\n<b>Banco: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\nCategoria: {especificarCateg(categID)['nomeCategoria']} ⛔🐖\n💵 Saldo Atual: R$ {saldoDisponivel}\n🐷 Cofre: R$ {cofreDisponivel}</b>\n\nDigite o valor do saque. Ex: 25,50",
                                            parse_mode="HTML")

                bot.register_next_step_handler(mensagem, processarValorResgatar, bancoID, categID)

            def processarValorResgatar(msg: types.Message, bancoID: int, categID: int):
                valorResgatado = float(msg.text)
                mes_ano = datetime.now().strftime('%Y-%m')
                saldoAtual = especificarBanco(bancoID)['saldoBanco']
                cofreAtual = especificarBanco(bancoID)['cofrinhoBanco']

                if (valorResgatado > cofreAtual):
                    bot.send_message(msg.chat.id, f"<b>PENGUIN BOT - FALHA AO RESGATAR ⛔🐖</b>\n\n<b>Valor: R$ {valorResgatado}\n🐖 Porquinho: R$ {cofreAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Faltam R$ {valorResgatado - cofreAtual} para realização do Saque</i></b>",
                                     parse_mode="HTML")
                elif (valorResgatado <= 0):
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - FALHA AO RESGATAR ⛔🐖</b>\n\n<b>Valor: R$ {valorResgatado}\n🐖 Porquinho: R$ {cofreAtual}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito não pode ser menor ou igual a 0</i></b>",
                                     parse_mode="HTML")
                else:
                    sacarCofre(valorResgatado,bancoID)
                    bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - SACAR COFRE ⛔🐖</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} ⛔🐖  ·  R$ {valorResgatado}\nSaldo ✅ : R$ {saldoAtual} → R$ {especificarBanco(bancoID)['saldoBanco']}\nCofre ⛔ : R$ {cofreAtual} → R$ {especificarBanco(bancoID)['cofrinhoBanco']}\n\n🐷 Resgatado no Cofre este mês: R$ {buscarCategDep(categID,mes_ano,bancoID)['total']}</b>",
                                     parse_mode="HTML")

            ## ----- FUNÇÃO TRANSF. ENTRE BANCOS ----
            @bot.callback_query_handler(func=lambda clique: clique.data.startswith('transfbanco'))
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

                bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Origem: {especificarBanco(bancoID)['nomeBanco']} {especificarBanco(bancoID)['emojiBanco']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoID)['saldoBanco']}\n\n</b>Escolha o banco remetente.",
                                 parse_mode="HTML",
                                 reply_markup=tecladoBancosDisp)

                @bot.callback_query_handler(func=lambda clique: int(especificarCateg(int(clique.data.split(':')[0]))['tipoTransf']) == 4)
                def digitarValorTransf(clique: types.CallbackQuery):
                    bot.answer_callback_query(clique.id)
                    bancoOrigem = int(clique.data.split(':')[2])
                    bancoDestino = int(clique.data.split(':')[1])
                    categID = int(clique.data.split(':')[0])

                    mensagem = bot.send_message(clique.message.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Origem: {especificarBanco(bancoOrigem)['nomeBanco']} {especificarBanco(bancoOrigem)['emojiBanco']}\n💵 Saldo Disponível: R$ {especificarBanco(bancoOrigem)['saldoBanco']}\n\nDestino: {especificarBanco(bancoDestino)['nomeBanco']} {especificarBanco(bancoDestino)['emojiBanco']}\n💵 Saldo Atual: R$ {especificarBanco(bancoDestino)['saldoBanco']}\n━━━━━━━━━━━━━━\nCategoria: {especificarCateg(categID)['nomeCategoria']} 🏦➡️🏦</b>\n\nDigite o valor que deseja transferir. Ex: 25,50",
                                                parse_mode="HTML")

                    bot.register_next_step_handler(mensagem, processarValorTransf, bancoOrigem, bancoDestino, categID)

                def processarValorTransf(msg: types.Message, bancoOrigem: int, bancoDestino: int, categID: int):
                    valorTransf = float(msg.text)
                    mes_ano = datetime.now().strftime('%Y-%m')
                    saldoAtualOrigem = especificarBanco(bancoOrigem)['saldoBanco']
                    saldoAtualDestino = especificarBanco(bancoDestino)['saldoBanco']

                    if (valorTransf > saldoAtualOrigem):
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Valor: R$ {valorTransf}\n💵 Conta: R$ {saldoAtualOrigem}\n━━━━━━━━━━━━━━\n<i>⚠️ Faltam R$ {valorTransf - saldoAtualOrigem} para realização do Saque</i></b>",
                                         parse_mode="HTML")
                    elif (valorTransf <= 0):
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>Valor: R$ {valorTransf}\n💵 Conta: R$ {saldoAtualOrigem}\n━━━━━━━━━━━━━━\n<i>⚠️ Valor do Depósito não pode ser menor ou igual a 0</i></b>",
                                         parse_mode="HTML")
                    else:
                        transfBanco(valorTransf, bancoOrigem, bancoDestino, categID)
                        bot.send_message(msg.chat.id,f"<b>PENGUIN BOT - TRANSF. ENTRE BANCOS 🏦➡️🏦</b>\n\n<b>{especificarCateg(categID)['nomeCategoria']} 🏦➡️🏦  ·  R$ {valorTransf}\n{especificarBanco(bancoOrigem)['nomeBanco']} {especificarBanco(bancoOrigem)['emojiBanco']}: R$ {saldoAtualOrigem} → R$ {especificarBanco(bancoOrigem)['saldoBanco']}  ❌\n{especificarBanco(bancoDestino)['nomeBanco']} {especificarBanco(bancoDestino)['emojiBanco']}: R$ {saldoAtualDestino} → R$ {especificarBanco(bancoDestino)['saldoBanco']}  ✅\n\n{especificarBanco(bancoOrigem)['emojiBanco']} {especificarBanco(bancoOrigem)['nomeBanco']} transferiu este mês: R$ {buscarCategDep(categID,mes_ano,bancoOrigem)['total']}</b>",
                                         parse_mode="HTML")


                #@bot.callback_query_handler(func=lambda clique: clique.data == 'transferenciaData' bancoID: bancoID)
            #def digitarValorTransf(bancoID: bancoID, clique: types.CallbackQuery):

            

    #bot.answer_callback_query(chamada.id)
    #bot.send_message(chamada.message.chat.id, resposta)

bot.infinity_polling()
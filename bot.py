from telethon import TelegramClient, events
from datetime import datetime

API_ID = 38804510
API_HASH = 'bf54fe106c43c9cca2647efedd8e28f6'
CANAL_ALVO = 'https://t.me/+2xPnsBucJ4phMWJh'

sinais = []
entrada_ativa = None
estrategia_atual = None
estrategia_nome = None

client = TelegramClient('bacbo_analise', API_ID, API_HASH)

def limpar_texto(texto):
    return texto.replace('**', '')

def detectar_tipo(mensagem):
    msg = limpar_texto(mensagem.lower())
    
    if 'entrada confirmada' in msg:
        return 'ENTRADA'
    if 'proteção' in msg and '1' in msg:
        return 'PROTEÇÃO 1'
    if 'proteção' in msg and '2' in msg:
        return 'PROTEÇÃO 2'
    if 'proteção' in msg and '3' in msg:
        return 'PROTEÇÃO 3'
    
    if 'tá pago' in msg or 'ta pago' in msg:
        if '🟠' in mensagem or 'empate' in msg:
            return 'EMPATE'
        return 'GREEN'
    
    if 'loss' in msg or '❌' in mensagem:
        return 'RED'
    
    return None

def detectar_cor(mensagem):
    msg = limpar_texto(mensagem.lower())
    if 'azul' in msg:
        return '🔵 Azul'
    elif 'vermelho' in msg:
        return '🔴 Vermelho'
    return None

def detectar_estrategia(mensagem):
    msg = limpar_texto(mensagem.upper())
    
    if 'PPP' in msg:
        return ('Estratégia 1 = PPP ou BBB', 'PPP')
    if 'BBB' in msg:
        return ('Estratégia 1 = PPP ou BBB', 'BBB')
    if 'PBPB' in msg or 'BPBP' in msg:
        return ('Estratégia 2 = PBPB ou BPBP', 'PBPB')
    if 'PPBB' in msg or 'BBPP' in msg:
        return ('Estratégia 3 = PPBB ou BBPP', 'PPBB')
    return (None, None)

def get_descricao(protecao):
    descricoes = {0: "(entrada normal)", 1: "(proteção 1)", 2: "(proteção 2)", 3: "(proteção 3)"}
    return descricoes.get(protecao, "")

async def enviar_stats():
    if not sinais:
        await client.send_message('me', "Nenhum sinal ainda!")
        return
    
    texto = "📊 ANÁLISE DE HOJE\n\n"
    
    total = len(sinais)
    greens = sum(1 for s in sinais if s['resultado'] == 'GREEN')
    empates = sum(1 for s in sinais if s['resultado'] == 'EMPATE')
    reds = sum(1 for s in sinais if s['resultado'] == 'RED')
    
    texto += f"Total: {total} | ✅ {greens} | 🟠 {empates} | ❌ {reds}\n"
    texto += f"P0: {sum(1 for s in sinais if s['protecao'] == 0)} | "
    texto += f"P1: {sum(1 for s in sinais if s['protecao'] == 1)} | "
    texto += f"P2: {sum(1 for s in sinais if s['protecao'] == 2)} | "
    texto += f"P3: {sum(1 for s in sinais if s['protecao'] == 3)}\n\n"
    
    estrategias = ['Estratégia 1 = PPP ou BBB', 'Estratégia 2 = PBPB ou BPBP', 'Estratégia 3 = PPBB ou BBPP']
    
    for est in estrategias:
        sinais_est = [s for s in sinais if s.get('estrategia') == est]
        if not sinais_est:
            continue
        
        nome = sinais_est[0].get('estrategia_nome', est)
        
        verdes = sum(1 for s in sinais_est if s['resultado'] == 'GREEN')
        empates_s = sum(1 for s in sinais_est if s['resultado'] == 'EMPATE')
        losses = sum(1 for s in sinais_est if s['resultado'] == 'RED')
        
        azul = sum(1 for s in sinais_est if s['cor'] == '🔵 Azul')
        vermelho = sum(1 for s in sinais_est if s['cor'] == '🔴 Vermelho')
        
        p0 = sum(1 for s in sinais_est if s['protecao'] == 0)
        p1 = sum(1 for s in sinais_est if s['protecao'] == 1)
        p2 = sum(1 for s in sinais_est if s['protecao'] == 2)
        p3 = sum(1 for s in sinais_est if s['protecao'] == 3)
        
        texto += f"━━━ {est} ━━━\n"
        texto += f"✅ {verdes} | 🟠 {empates_s} | ❌ {losses}\n"
        texto += f"🔵: {azul} | 🔴: {vermelho}\n"
        texto += f"P0:{p0} P1:{p1} P2:{p2} P3:{p3}\n\n"
    
    await client.send_message('me', texto)

@client.on(events.NewMessage(chats=CANAL_ALVO))
async def handler(event):
    global entrada_ativa, estrategia_atual, estrategia_nome
    
    msg = event.message.text or ""
    hora = event.message.date
    tipo = detectar_tipo(msg)
    cor = detectar_cor(msg)
    estrategia, nome = detectar_estrategia(msg)
    
    print(f"[{hora.strftime('%H:%M')}] {msg[:30]}... | {tipo}")
    
    if estrategia:
        estrategia_atual = estrategia
        estrategia_nome = nome
    
    if tipo == 'ENTRADA':
        entrada_ativa = {'hora': hora, 'cor': cor if cor else '❓', 'protecao': 0, 'resultado': None, 'estrategia': estrategia_atual, 'estrategia_nome': estrategia_nome, 'hora': hora}
        await client.send_message('me', f"📥 ENTRADA: {entrada_ativa['cor']}")
    
    elif tipo == 'PROTEÇÃO 1':
        if entrada_ativa and entrada_ativa['resultado'] is None:
            entrada_ativa['protecao'] = 1
            await client.send_message('me', f"⚠️ Proteção 1")
    
    elif tipo == 'PROTEÇÃO 2':
        if entrada_ativa and entrada_ativa['resultado'] is None:
            entrada_ativa['protecao'] = 2
            await client.send_message('me', f"⚠️ Proteção 2")
    
    elif tipo == 'PROTEÇÃO 3':
        if entrada_ativa and entrada_ativa['resultado'] is None:
            entrada_ativa['protecao'] = 3
            await client.send_message('me', f"⚠️ Proteção 3")
    
    elif tipo == 'GREEN':
        if entrada_ativa and entrada_ativa['resultado'] is None:
            protecao = entrada_ativa['protecao']
            desc = get_descricao(protecao)
            entrada_ativa['resultado'] = 'GREEN'
            entrada_ativa['estrategia'] = estrategia_atual
            entrada_ativa['estrategia_nome'] = estrategia_nome
            sinais.append(entrada_ativa)
            await client.send_message('me', f"✅ GREEN {entrada_ativa['cor']} na P{protecao}! {desc}")
            entrada_ativa = None
    
    elif tipo == 'EMPATE':
        if entrada_ativa and entrada_ativa['resultado'] is None:
            protecao = entrada_ativa['protecao']
            desc = get_descricao(protecao)
            entrada_ativa['resultado'] = 'EMPATE'
            entrada_ativa['estrategia'] = estrategia_atual
            entrada_ativa['estrategia_nome'] = estrategia_nome
            sinais.append(entrada_ativa)
            await client.send_message('me', f"🟠 EMPATE {entrada_ativa['cor']} na P{protecao}! {desc}")
            entrada_ativa = None
    
    elif tipo == 'RED':
        if entrada_ativa and entrada_ativa['resultado'] is None:
            entrada_ativa['resultado'] = 'RED'
            entrada_ativa['estrategia'] = estrategia_atual
            entrada_ativa['estrategia_nome'] = estrategia_nome
            sinais.append(entrada_ativa)
            await client.send_message('me', f"❌ LOSS {entrada_ativa['cor']} depois da P3")
            entrada_ativa = None

@client.on(events.NewMessage(pattern='/stats'))
async def cmd_stats(event):
    await enviar_stats()

print("🤖 Bot iniciado!")
client.start()
client.run_until_disconnected()

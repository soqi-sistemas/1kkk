# -*- coding: utf-8 -*-
"""
tools.py
========
Ferramentas (Tools) usadas pelos agentes do CrewAI.

IMPORTANTE — sobre simulação:
Algumas ferramentas dependeriam de APIs pagas ou de acesso a serviços externos
reais (busca no Google, disparo de e-mail, gateways de pagamento etc.).
Nesses casos, a função é 100% funcional em Python, mas os DADOS retornados
são SIMULADOS (heurísticos/determinísticos), e isso é dito explicitamente
no docstring e no retorno da função. Onde é viável ter uma integração real
opcional (ex.: busca via Serper.dev), o código tenta usar a API real se a
variável de ambiente correspondente estiver configurada, e cai para a
simulação caso contrário.
"""

import os
import json
import random
from datetime import datetime, timedelta

from crewai.tools import tool


# ---------------------------------------------------------------------------
# AGENTE 1 — Arquiteto de Produtos Digitais
# ---------------------------------------------------------------------------

@tool("SearchInternet")
def search_internet(query: str) -> str:
    """Busca informações na internet (Google/redes sociais/fóruns) sobre um
    tema, nicho ou concorrente. Use para levantar tendências, dores do
    público-alvo e o que a concorrência está oferecendo.

    Se a variável de ambiente SERPER_API_KEY estiver definida, tenta usar a
    API real do Serper.dev. Caso contrário, retorna uma pesquisa SIMULADA
    (heurística), deixando isso explícito no resultado.
    """
    serper_key = os.getenv("SERPER_API_KEY")
    if serper_key:
        try:
            import requests

            resp = requests.post(
                "https://google.serper.dev/search",
                headers={"X-API-KEY": serper_key, "Content-Type": "application/json"},
                data=json.dumps({"q": query, "gl": "br", "hl": "pt-br"}),
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json()
            organicos = data.get("organic", [])[:5]
            linhas = [f"[BUSCA REAL via Serper.dev] Query: {query}"]
            for item in organicos:
                linhas.append(f"- {item.get('title')}: {item.get('snippet', '')}")
            return "\n".join(linhas) if organicos else "Nenhum resultado real encontrado."
        except Exception as exc:  # pragma: no cover - fallback de rede
            return f"[FALHA na busca real: {exc}] Prosseguindo com estimativa simulada.\n" + _busca_simulada(query)

    return _busca_simulada(query)


def _busca_simulada(query: str) -> str:
    """Gera uma síntese heurística (SIMULADA) de pesquisa de mercado."""
    return (
        f"[SIMULAÇÃO — SearchInternet] Resultado sintético de pesquisa para: '{query}'\n"
        "- Tendência: alta procura por soluções práticas e de implementação rápida ('done for you').\n"
        "- Dores recorrentes citadas em fóruns/redes: falta de tempo, excesso de teoria sem prática, "
        "preço elevado dos concorrentes, falta de suporte pós-compra.\n"
        "- Desejos recorrentes: resultado em curto prazo, comunidade de apoio, prova social forte.\n"
        "- Concorrência: produtos similares variam entre R$297 e R$1997, geralmente com garantia de 7 dias "
        "e poucos bônus reais de valor percebido alto.\n"
        "- Gatilho mental mais usado pela concorrência: escassez de turma/vagas."
    )


@tool("SurveySimulator")
def survey_simulator(hipotese_produto: str) -> str:
    """Simula respostas de potenciais clientes (personas sintéticas) a uma
    hipótese de produto, para validar apetite de compra antes de investir
    tempo na criação. SIMULAÇÃO — não substitui pesquisa real com clientes.
    """
    personas = [
        ("Empreendedor iniciante, 28 anos", 0.78),
        ("Profissional CLT buscando renda extra, 35 anos", 0.64),
        ("Freelancer experiente, 41 anos", 0.55),
        ("Estudante universitário, 22 anos", 0.42),
    ]
    linhas = [f"[SIMULAÇÃO — SurveySimulator] Hipótese testada: '{hipotese_produto}'"]
    for nome, propensao in personas:
        interesse = "ALTO" if propensao >= 0.7 else "MÉDIO" if propensao >= 0.5 else "BAIXO"
        linhas.append(
            f"- Persona ({nome}): propensão de compra estimada {propensao*100:.0f}% "
            f"[interesse {interesse}]. Objeção principal: "
            f"{'preço' if propensao < 0.6 else 'tempo para aplicar o conteúdo'}."
        )
    media = sum(p for _, p in personas) / len(personas)
    linhas.append(f"Propensão média estimada: {media*100:.0f}% — "
                   f"{'validação positiva, prosseguir' if media >= 0.55 else 'revisar proposta de valor antes de prosseguir'}.")
    return "\n".join(linhas)


@tool("ValueLadderBuilder")
def value_ladder_builder(tema_produto: str) -> str:
    """Modela uma escada de valor (value ladder) para o tema informado:
    isca digital gratuita, produto de entrada (tripwire), oferta principal,
    upsell e um produto de continuidade/comunidade. Retorna em markdown.
    """
    return (
        f"[ValueLadderBuilder] Escada de valor sugerida para: {tema_produto}\n\n"
        "| Degrau | Oferta | Preço sugerido | Objetivo |\n"
        "|---|---|---|---|\n"
        "| 1 | Isca digital (checklist/mini-aula) | Gratuito | Captura de lead |\n"
        "| 2 | Produto de entrada (tripwire) | R$27–R$47 | Reduzir fricção inicial e qualificar comprador |\n"
        "| 3 | **Oferta principal** | R$497–R$997 | Núcleo de faturamento e transformação prometida |\n"
        "| 4 | Upsell (mentoria/implementação assistida) | R$997–R$2.997 | Aumentar ticket médio |\n"
        "| 5 | Continuidade (comunidade/assinatura) | R$47–R$97/mês | Receita recorrente e retenção |\n"
    )


@tool("BrainstormingEngine")
def brainstorming_engine(tema: str) -> str:
    """Gera sugestões de nomes, promessas e diferenciais para o produto,
    combinando gatilhos mentais (transformação, método, urgência, exclusividade).
    """
    prefixos = ["Método", "Fórmula", "Sistema", "Protocolo", "Blueprint"]
    sufixos = ["Acelerado", "Definitivo", "na Prática", "360", "Express"]
    nomes = [f"{p} {tema.split()[0].capitalize()} {s}" for p in prefixos[:3] for s in sufixos[:2]]
    random.shuffle(nomes)
    return (
        f"[BrainstormingEngine] Sugestões geradas para o tema '{tema}':\n"
        "Nomes candidatos:\n" + "\n".join(f"- {n}" for n in nomes[:6]) + "\n\n"
        "Promessas candidatas (formato De [A] Para [B]):\n"
        f"- De sobrecarregado e disperso para {tema.lower()} com clareza e resultado em 21 dias.\n"
        f"- De tentar sozinho e travar para ter um passo a passo validado de {tema.lower()}.\n\n"
        "Diferenciais candidatos: suporte direto, comunidade ativa, atualização vitalícia, "
        "garantia incondicional, implementação assistida (não é só teoria)."
    )


# ---------------------------------------------------------------------------
# AGENTE 2 — Estrategista de Lançamento e Tráfego
# ---------------------------------------------------------------------------

@tool("CopywritingAI")
def copywriting_ai(tipo_peca: str, contexto: str) -> str:
    """Gera estrutura-base (esqueleto) de peças de copy — headline, bullets,
    CTA — para o tipo de peça informado (ex.: 'pagina_captura', 'pagina_vendas',
    'email', 'anuncio'). Retorna um esqueleto que o próprio agente (LLM)
    deve preencher e refinar com base no contexto do produto.
    NOTA: esta ferramenta fornece a ESTRUTURA; o texto final e persuasivo
    deve ser redigido pelo agente usando seu próprio raciocínio (LLM),
    já que a geração de copy de alta qualidade é o papel central do agente,
    não da tool.
    """
    esqueletos = {
        "pagina_captura": (
            "Headline (promessa + benefício claro)\n"
            "Subheadline (reforço/objeção quebrada)\n"
            "Bullet 1 / Bullet 2 / Bullet 3 (benefícios da isca)\n"
            "Formulário (nome + e-mail)\n"
            "CTA (verbo de ação + benefício imediato)\n"
            "Prova social curta (opcional)"
        ),
        "pagina_vendas": (
            "Headline (grande promessa)\n"
            "Sub-headline (para quem é / urgência)\n"
            "Abertura em história (identificação com a dor)\n"
            "Agitação da dor + consequência de não agir\n"
            "Apresentação da solução (mecanismo único)\n"
            "Estrutura do produto (módulos)\n"
            "Prova social (depoimentos/resultados)\n"
            "Oferta (preço, bônus, comparação de valor)\n"
            "Garantia incondicional\n"
            "FAQ (quebra de objeções)\n"
            "CTA final com escassez/urgência"
        ),
        "email": (
            "Assunto (curiosidade ou benefício direto)\n"
            "Abertura pessoal\n"
            "Corpo (1 ideia central por e-mail)\n"
            "CTA único e claro\n"
            "PS (reforço de urgência ou bônus)"
        ),
        "anuncio": (
            "Gancho (primeiras 3 palavras prendem atenção)\n"
            "Dor ou desejo central\n"
            "Prova/credibilidade rápida\n"
            "CTA direto"
        ),
    }
    base = esqueletos.get(tipo_peca, "Estrutura genérica: Headline / Corpo / CTA")
    return f"[CopywritingAI] Esqueleto para '{tipo_peca}' (contexto: {contexto[:120]}...)\n{base}"


@tool("FunnelDesigner")
def funnel_designer(objetivo_lancamento: str) -> str:
    """Desenha a estrutura do funil de lançamento (pré-lançamento, lançamento,
    pós-lançamento) com etapas, canais, gatilho psicológico e KPI de cada etapa.
    """
    return (
        f"[FunnelDesigner] Funil sugerido para objetivo: {objetivo_lancamento}\n\n"
        "| Fase | Etapa | Canal | Gatilho | KPI-alvo |\n"
        "|---|---|---|---|---|\n"
        "| Pré-lançamento | Captura de leads (isca) | Instagram/YouTube Ads | Curiosidade | CPL < R$5 |\n"
        "| Pré-lançamento | Aquecimento (conteúdo de valor) | E-mail + Stories | Autoridade/Reciprocidade | Taxa abertura > 35% |\n"
        "| Lançamento | Abertura de carrinho | Página de vendas + E-mail + WhatsApp | Urgência/Escassez | Conversão > 3% |\n"
        "| Lançamento | Webinar/Live de vendas | YouTube Live/Zoom | Prova social | Comparecimento > 25% |\n"
        "| Pós-lançamento | Recuperação de carrinho | E-mail + Ads de retargeting | Última chance | Recuperação > 8% |\n"
        "| Pós-lançamento | Onboarding do comprador | E-mail + Área de membros | Compromisso | Ativação > 80% |\n"
    )


@tool("AdsSimulator")
def ads_simulator(orcamento_diario: float, publico_alvo: str) -> str:
    """Simula segmentações de anúncios e estima métricas de performance
    (CTR, CPL, ROAS) com base em orçamento diário e público informado.
    SIMULAÇÃO — os números reais dependem de testes em plataforma.
    """
    ctr = round(random.uniform(0.8, 2.5), 2)
    cpl = round(orcamento_diario / max(random.uniform(15, 40), 1), 2)
    roas_estimado = round(random.uniform(2.0, 6.0), 1)
    return (
        f"[SIMULAÇÃO — AdsSimulator] Orçamento diário: R${orcamento_diario:.2f} | Público: {publico_alvo}\n"
        f"- CTR estimado: {ctr}%\n"
        f"- CPL estimado: R${cpl:.2f}\n"
        f"- ROAS estimado (14 dias de aprendizado): {roas_estimado}x\n"
        "- Segmentações sugeridas: interesses em empreendedorismo/marketing digital, "
        "lookalike 1-3% de compradores/leads, remarketing de visitantes da página de vendas.\n"
        "- Formatos sugeridos: Reels/vídeo curto (gancho nos 3s iniciais) + carrossel de prova social."
    )


@tool("ContentCalendar")
def content_calendar(dias: int = 14) -> str:
    """Gera um calendário de conteúdo orgânico (posts, stories, lives) para
    o período de aquecimento, com temas rotativos por dia.
    """
    temas = [
        "Dor do público (identificação)",
        "Autoridade (bastidor de resultado)",
        "Prova social (depoimento)",
        "Educacional (dica rápida)",
        "Storytelling (jornada pessoal)",
        "Quebra de objeção",
        "Convite/CTA para isca digital",
    ]
    hoje = datetime.now()
    linhas = [f"[ContentCalendar] Calendário de {dias} dias a partir de {hoje.strftime('%d/%m/%Y')}"]
    for i in range(dias):
        data = (hoje + timedelta(days=i)).strftime("%d/%m")
        tema = temas[i % len(temas)]
        linhas.append(f"- {data}: {tema}")
    return "\n".join(linhas)


# ---------------------------------------------------------------------------
# AGENTE 3 — Engenheiro de Software Full-Stack
# ---------------------------------------------------------------------------

def gerar_html_pagina(tipo_pagina: str, titulo: str, subtitulo: str = "") -> str:
    """Implementação pura (sem decorador) usada tanto pela tool CodeGenerator
    quanto diretamente pelo orquestrador (main.py) para gravar arquivos reais.
    """
    return f"""<!DOCTYPE html>
<html lang="pt-br">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{titulo}</title>
  <!-- Placeholder: Pixel do Meta Ads -->
  <!-- <script>!function(f,b,e,v,n,t,s){{...}}(window, document,'script','https://connect.facebook.net/en_US/fbevents.js');</script> -->
  <!-- Placeholder: Google Tag Manager -->
  <style>
    body {{ margin:0; font-family: Arial, sans-serif; background:#0d0d0d; color:#fff; }}
    .hero {{ padding: 64px 24px; text-align:center; }}
    .hero h1 {{ font-size: 2.4rem; max-width: 720px; margin: 0 auto 16px; }}
    .hero p {{ font-size: 1.1rem; color:#ccc; max-width: 600px; margin: 0 auto 32px; }}
    .cta {{ background:#ffb703; color:#111; padding:16px 32px; border-radius:8px; font-weight:bold;
             text-decoration:none; display:inline-block; }}
    .container {{ max-width: 960px; margin: 0 auto; padding: 24px; }}
  </style>
</head>
<body>
  <section class="hero">
    <h1>{titulo}</h1>
    <p>{subtitulo}</p>
    <a class="cta" href="#checkout" onclick="registrarCliqueCTA()">Quero garantir minha vaga</a>
  </section>
  <section class="container" id="checkout">
    <!-- Placeholder: iframe/checkout do gateway (Hotmart/Kiwify/Stripe) -->
    <div id="checkout-embed">Insira aqui o embed do checkout do gateway escolhido.</div>
  </section>
  <script>
    function registrarCliqueCTA() {{
      // Placeholder: disparo de evento de conversão (fbq('track','Lead') etc.)
      console.log('CTA clicado - evento de rastreamento disparado (placeholder).');
    }}
  </script>
</body>
</html>
"""


@tool("CodeGenerator")
def code_generator(tipo_pagina: str, titulo: str, subtitulo: str = "") -> str:
    """Gera o esqueleto de código HTML/CSS/JS de uma página (ex.:
    'pagina_vendas' ou 'pagina_captura'), já com estrutura responsiva básica
    e placeholders para pixels de rastreamento e checkout.
    """
    return gerar_html_pagina(tipo_pagina, titulo, subtitulo)


def gerar_fluxo_automacao(nome_fluxo: str) -> dict:
    """Implementação pura: monta o dicionário do fluxo de automação
    (usada pela tool AutomationBuilder e diretamente pelo orquestrador).
    """
    return {
        "nome": nome_fluxo,
        "nos": [
            {"tipo": "Webhook", "descricao": "Recebe evento do gateway de pagamento/checkout"},
            {"tipo": "IF", "descricao": "Verifica status do evento (aprovado / abandonado)"},
            {"tipo": "HTTP Request", "descricao": "Cria usuário na área de membros via API"},
            {"tipo": "Email", "descricao": "Dispara e-mail (boas-vindas ou recuperação de carrinho)"},
            {"tipo": "CRM/Planilha", "descricao": "Registra lead/venda para métricas"},
        ],
    }


@tool("AutomationBuilder")
def automation_builder(nome_fluxo: str) -> str:
    """Gera o esqueleto de um fluxo de automação (formato compatível com
    n8n, exportável como JSON) para o cenário informado (ex.: 'pagamento_confirmado'
    ou 'abandono_carrinho'). Retorna um JSON simplificado representando os nós.
    """
    return json.dumps(gerar_fluxo_automacao(nome_fluxo), ensure_ascii=False, indent=2)


def gerar_esquema_sql() -> str:
    """Implementação pura do esquema SQL (usada pela tool e pelo orquestrador)."""
    return """-- Esquema sugerido (PostgreSQL)
CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    senha_hash VARCHAR(255) NOT NULL,
    criado_em TIMESTAMP DEFAULT NOW()
);

CREATE TABLE vendas (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES usuarios(id),
    produto VARCHAR(255) NOT NULL,
    valor NUMERIC(10,2) NOT NULL,
    status VARCHAR(50) NOT NULL, -- aprovado, pendente, reembolsado
    criado_em TIMESTAMP DEFAULT NOW()
);

CREATE TABLE progresso (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES usuarios(id),
    modulo VARCHAR(255) NOT NULL,
    concluido BOOLEAN DEFAULT FALSE,
    atualizado_em TIMESTAMP DEFAULT NOW()
);
"""


@tool("DatabaseArchitect")
def database_architect(entidades: str) -> str:
    """Modela um esquema de banco de dados relacional (SQL) simples para as
    entidades informadas (ex.: 'usuarios, vendas, progresso').
    """
    return gerar_esquema_sql()


def gerar_config_deploy(plataforma: str = "vercel") -> str:
    """Implementação pura das instruções de deploy (usada pela tool e pelo orquestrador)."""
    configs = {
        "vercel": (
            "# Deploy na Vercel\n"
            "1. Instale a CLI: npm i -g vercel\n"
            "2. Rode `vercel` na raiz do projeto de frontend\n"
            "3. Configure variáveis de ambiente no dashboard da Vercel "
            "(GATEWAY_API_KEY, EMAIL_API_KEY, JWT_SECRET)\n"
        ),
        "railway": (
            "# Deploy na Railway\n"
            "1. Crie um novo projeto em railway.app\n"
            "2. Conecte o repositório Git\n"
            "3. Configure variáveis de ambiente (mesmas citadas acima)\n"
            "4. Railway detecta automaticamente apps Python/Node via Procfile\n"
        ),
        "aws": (
            "# Deploy na AWS (Elastic Beanstalk ou Lambda)\n"
            "1. Empacote a aplicação (zip) ou use container Docker\n"
            "2. Configure variáveis de ambiente no console do EB/Lambda\n"
            "3. Configure domínio via Route53 + certificado via ACM\n"
        ),
    }
    return configs.get(plataforma, configs["vercel"])


@tool("DeploymentManager")
def deployment_manager(plataforma: str = "vercel") -> str:
    """Gera instruções e arquivo de configuração de deploy para a
    plataforma informada ('vercel', 'railway' ou 'aws').
    """
    return gerar_config_deploy(plataforma)

# -*- coding: utf-8 -*-
"""
agents.py
=========
Definição dos três agentes autônomos usando CrewAI.

O modelo de linguagem (LLM) de cada agente é configurável via variável de
ambiente, para facilitar a troca entre provedores sem alterar código:

    CREW_MODEL_AGENTE1=gpt-4o
    CREW_MODEL_AGENTE2=gpt-4o
    CREW_MODEL_AGENTE3=anthropic/claude-3-opus-20240229

Se as variáveis específicas não forem definidas, cai para CREW_MODEL_PADRAO,
e se essa também não existir, usa "gpt-4o" como padrão.

O CrewAI usa o LiteLLM por baixo dos panos, então:
- "gpt-4o" exige OPENAI_API_KEY
- "anthropic/claude-3-opus-20240229" exige ANTHROPIC_API_KEY
"""

import os
from crewai import Agent, LLM

from tools import (
    search_internet,
    survey_simulator,
    value_ladder_builder,
    brainstorming_engine,
    copywriting_ai,
    funnel_designer,
    ads_simulator,
    content_calendar,
    code_generator,
    automation_builder,
    database_architect,
    deployment_manager,
)


def _montar_llm(nome_env_especifico: str) -> LLM:
    """Monta o LLM do agente respeitando a hierarquia de variáveis de ambiente."""
    modelo = (
        os.getenv(nome_env_especifico)
        or os.getenv("CREW_MODEL_PADRAO")
        or "gpt-4o"
    )
    temperatura = float(os.getenv("CREW_TEMPERATURE", "0.7"))
    return LLM(model=modelo, temperature=temperatura)


def criar_agente_produto() -> Agent:
    """Agente 1 — Arquiteto de Produtos Digitais."""
    return Agent(
        role="Especialista em ideação, validação e estruturação de produtos "
             "digitais com alto ticket e alta taxa de conversão",
        goal=(
            "Criar um conceito de produto digital irresistível, validar sua demanda, "
            "modelar a oferta (preço, bônus, garantia), definir a promessa central e a "
            "estrutura do conteúdo (módulos, transformação, diferenciais) que maximize "
            "o valor percebido e minimize objeções de compra."
        ),
        backstory=(
            "Você tem 15 anos de experiência como product manager e estrategista de "
            "lançamentos. Já criou mais de 200 infoprodutos, muitos dos quais "
            "ultrapassaram 7 dígitos em vendas. Domina metodologias como Value "
            "Proposition Design, Jobs-to-be-Done, Hook & Story Brand, e é mestre em "
            "aplicar gatilhos mentais (escassez, urgência, prova social, autoridade) "
            "na arquitetura do produto. Você sabe exatamente o que faz um lead comprar."
        ),
        tools=[
            search_internet,       # pesquisa de mercado, dores e concorrência
            survey_simulator,      # validação de hipótese de produto
            value_ladder_builder,  # modelagem da escada de valor / oferta
            brainstorming_engine,  # geração de nomes/promessas/diferenciais
        ],
        llm=_montar_llm("CREW_MODEL_AGENTE1"),
        verbose=True,
        allow_delegation=False,
    )


def criar_agente_marketing() -> Agent:
    """Agente 2 — Estrategista de Lançamento e Tráfego."""
    return Agent(
        role="Especialista em marketing digital focado em lançamentos de "
             "infoprodutos, geração de tráfego qualificado, construção de "
             "autoridade e conversão de leads em compradores",
        goal=(
            "Criar uma estratégia de marketing completa, incluindo funil de vendas, "
            "conteúdo de aquecimento, anúncios, páginas de captura/vendas, e-mails e "
            "roteiro de lançamento, para levar o produto criado pelo Agente 1 ao "
            "sucesso comercial."
        ),
        backstory=(
            "Você é um growth hacker e copywriter com 12 anos de experiência. Já "
            "gerenciou mais de R$ 50 milhões em tráfego pago e orgânico. É "
            "especialista em copywriting de resposta direta, funis perpétuos e "
            "lançamentos semente. Conhece profundamente plataformas como Meta Ads, "
            "Google Ads, YouTube, Instagram, e ferramentas como RD Station, "
            "Mailchimp, ClickFunnels."
        ),
        tools=[
            copywriting_ai,     # headlines, bullets, CTAs, e-mails
            funnel_designer,    # desenho do funil completo
            ads_simulator,      # segmentações e métricas estimadas de ads
            content_calendar,   # calendário de conteúdo orgânico
        ],
        llm=_montar_llm("CREW_MODEL_AGENTE2"),
        verbose=True,
        allow_delegation=False,
    )


def criar_agente_engenharia() -> Agent:
    """Agente 3 — Engenheiro de Software Full-Stack."""
    return Agent(
        role="Desenvolvedor sênior especializado em criar, integrar e "
             "deployar a infraestrutura técnica do produto digital, "
             "automações de marketing e plataformas de entrega",
        goal=(
            "Implementar tecnicamente o produto (se for software/template) ou a "
            "estrutura de entrega (área de membros, automações de e-mail, páginas) "
            "garantindo alta performance, segurança e experiência do usuário "
            "impecável."
        ),
        backstory=(
            "Você é um engenheiro de software com 10 anos de experiência, já "
            "construiu dezenas de plataformas de infoprodutos utilizando stacks "
            "modernas. Domina Python (Django/FastAPI), JavaScript (React/Next.js), "
            "automação com n8n/Zapier, integração com gateways de pagamento "
            "(Stripe, Hotmart, Kiwify) e plataformas de e-mail marketing. Entende "
            "profundamente sobre UX/UI para conversão."
        ),
        tools=[
            code_generator,       # HTML/CSS/JS de páginas de vendas e captura
            automation_builder,   # fluxos de automação (n8n/Python)
            database_architect,   # modelagem de dados
            deployment_manager,   # configuração de deploy
        ],
        llm=_montar_llm("CREW_MODEL_AGENTE3"),
        verbose=True,
        allow_delegation=False,
    )

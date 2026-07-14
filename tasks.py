# -*- coding: utf-8 -*-
"""
tasks.py
========
Fábricas de Task do CrewAI. Cada função monta a descrição da tarefa
dinamicamente (com base na ideia inicial, em documentos de etapas
anteriores e, se houver, no feedback de uma rodada de revisão).
"""

from crewai import Task, Agent


MARCADOR_REVISAO = "## SUGESTAO_REVISAO_PRODUTO"


def criar_task_arquitetura(agente: Agent, ideia_inicial: str, feedback: str = None) -> Task:
    """Task do Agente 1 — Documento de Arquitetura do Produto.

    Se `feedback` for informado, a tarefa pede uma REVISÃO do documento
    anterior incorporando as sugestões vindas do Agente 2.
    """
    instrucao_revisao = ""
    if feedback:
        instrucao_revisao = (
            "\n\nATENÇÃO — ISTO É UMA REVISÃO: você já produziu uma primeira versão "
            "deste documento. O especialista de marketing (Agente 2) analisou a oferta "
            "e sugeriu os seguintes ajustes:\n"
            f"\"\"\"\n{feedback}\n\"\"\"\n"
            "Revise o Documento de Arquitetura do Produto incorporando essas sugestões "
            "sempre que fizerem sentido estratégico, mantendo a coerência da promessa "
            "central e da oferta. Produza a versão revisada COMPLETA (não apenas o diff)."
        )

    descricao = (
        f"Ideia inicial de produto/segmento fornecida pelo usuário: \"{ideia_inicial}\"\n\n"
        "Use suas ferramentas (SearchInternet, SurveySimulator, ValueLadderBuilder, "
        "BrainstormingEngine) para embasar suas decisões. Em seguida, produza um "
        "**Documento de Arquitetura do Produto** completo, em markdown, contendo "
        "EXATAMENTE estas seções, nesta ordem:\n"
        "1. Análise de mercado e persona resumida (dores, desejos, objeções).\n"
        "2. Promessa principal e transformação prometida (de A → B).\n"
        "3. Nome do produto e justificativa (gatilhos mentais utilizados).\n"
        "4. Estrutura modular do conteúdo (módulos, aulas, bônus).\n"
        "5. Oferta completa: preço cheio, preço de lançamento, condição de pagamento, "
        "bônus exclusivos, garantia incondicional.\n"
        "6. Estratégia de diferenciação (por que esse produto é único?).\n"
        "7. Script de Vendas sugerido (gancho, história, apresentação da oferta, "
        "fechamento) — para uso do agente de marketing."
        + instrucao_revisao
    )

    return Task(
        description=descricao,
        expected_output=(
            "Um documento markdown completo e bem estruturado com as 7 seções "
            "especificadas, pronto para ser consumido pelo Estrategista de Marketing."
        ),
        agent=agente,
    )


def criar_task_marketing(agente: Agent, documento_produto: str) -> Task:
    """Task do Agente 2 — Plano de Marketing Digital.

    Instrui o agente a incluir a seção MARCADOR_REVISAO apenas se identificar
    necessidade real de ajuste na oferta — isso é o que main.py usa para
    decidir se dispara uma nova rodada de revisão no Agente 1.
    """
    descricao = (
        "Você recebeu o seguinte Documento de Arquitetura do Produto, produzido "
        "pelo Arquiteto de Produtos Digitais:\n"
        f"\"\"\"\n{documento_produto}\n\"\"\"\n\n"
        "Use suas ferramentas (CopywritingAI, FunnelDesigner, AdsSimulator, "
        "ContentCalendar) para embasar suas decisões. Em seguida, produza um "
        "**Plano de Marketing Digital** completo, em markdown, contendo "
        "EXATAMENTE estas seções, nesta ordem:\n"
        "1. Resumo da oferta e persona-alvo.\n"
        "2. Funil de lançamento detalhado (pré-lançamento, lançamento, "
        "pós-lançamento) com etapas, canais e KPIs.\n"
        "3. Copy para página de captura (lead magnet atrelado ao produto) e "
        "página de vendas (estrutura AIDA, prova social, objeções quebradas).\n"
        "4. Sequência de e-mails de lançamento (7 a 10 e-mails) com assunto, "
        "corpo e call-to-action.\n"
        "5. Estratégia de tráfego pago: segmentações sugeridas, exemplos de "
        "criativos (texto + imagem/vídeo), orçamento diário e lances.\n"
        "6. Roteiro de conteúdo orgânico (posts, stories, vídeos) durante o "
        "período de aquecimento.\n"
        "7. Sugestões de parcerias e afiliados.\n"
        "8. Métricas de sucesso esperadas (taxa de abertura, conversão de "
        "página, CPL etc.).\n\n"
        "IMPORTANTE — GATILHO DE REVISÃO: se, ao montar este plano, você "
        f"identificar que a OFERTA do produto (preço, bônus, garantia ou "
        "promessa) precisa de ajuste para o marketing funcionar melhor, "
        f"inclua ao FINAL do documento uma seção intitulada exatamente "
        f"`{MARCADOR_REVISAO}` com um resumo objetivo (3 a 6 linhas) do que "
        "deveria mudar na oferta. Caso NÃO haja necessidade de ajuste, "
        "simplesmente NÃO inclua essa seção."
    )

    return Task(
        description=descricao,
        expected_output=(
            "Um documento markdown completo com as 8 seções especificadas e, "
            f"opcionalmente, a seção `{MARCADOR_REVISAO}` ao final."
        ),
        agent=agente,
    )


def criar_task_tecnica(agente: Agent, documento_produto: str, plano_marketing: str) -> Task:
    """Task do Agente 3 — Pacote Técnico de Implementação."""
    descricao = (
        "Você recebeu o Documento de Arquitetura do Produto e o Plano de "
        "Marketing Digital abaixo:\n\n"
        f"--- DOCUMENTO DE PRODUTO ---\n\"\"\"\n{documento_produto}\n\"\"\"\n\n"
        f"--- PLANO DE MARKETING ---\n\"\"\"\n{plano_marketing}\n\"\"\"\n\n"
        "Use suas ferramentas (CodeGenerator, AutomationBuilder, "
        "DatabaseArchitect, DeploymentManager) para gerar as especificações "
        "técnicas necessárias. Em seguida, produza um **Pacote Técnico de "
        "Implementação** (em markdown, descrevendo e citando os trechos de "
        "código relevantes) contendo:\n"
        "1. Especificação da página de vendas responsiva (HTML/CSS/JS) "
        "seguindo a copy do plano de marketing, com pixels de rastreamento "
        "e integração com checkout.\n"
        "2. Especificação da landing page de captura com integração a uma "
        "API de e-mail marketing (ex.: Mailchimp).\n"
        "3. Especificação do script de automação (n8n ou Python) para: "
        "(a) ao receber pagamento confirmado via webhook, criar o usuário "
        "na área de membros e disparar e-mail de boas-vindas; (b) ao "
        "detectar abandono de carrinho, enviar sequência de recuperação.\n"
        "4. Especificação da área de membros (HTML/CSS/JS) com controle de "
        "acesso por JWT e tracking de progresso.\n"
        "5. Instruções de deploy (variáveis de ambiente e integrações "
        "necessárias).\n"
        "6. Abordagem de testes unitários/integração recomendada.\n"
        "7. Especificação de um dashboard simples de métricas do "
        "lançamento.\n\n"
        "NOTA: os arquivos de código-fonte completos (HTML, Python, JSON de "
        "automação, SQL) serão gerados separadamente pelo orquestrador a "
        "partir das mesmas ferramentas; este documento deve descrever e "
        "justificar as escolhas técnicas de forma que fique coerente com "
        "esses arquivos."
    )

    return Task(
        description=descricao,
        expected_output=(
            "Um documento markdown completo cobrindo as 7 áreas técnicas "
            "especificadas, coerente com o produto e o plano de marketing."
        ),
        agent=agente,
    )

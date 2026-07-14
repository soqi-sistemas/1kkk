# -*- coding: utf-8 -*-
"""
main.py
=======
Orquestrador do sistema multiagente de criação de produtos digitais.

Fluxo:
1. Recebe a ideia inicial (argumento de linha de comando ou input()).
2. Agente 1 (Arquiteto de Produtos Digitais) cria o Documento de Arquitetura
   do Produto.
3. Agente 2 (Estrategista de Lançamento e Tráfego) lê esse documento e cria
   o Plano de Marketing Digital. Se o Agente 2 incluir a seção
   `## SUGESTAO_REVISAO_PRODUTO`, o orquestrador devolve esse feedback ao
   Agente 1, que revisa o documento — loop de até 2 rodadas.
4. Agente 3 (Engenheiro de Software Full-Stack) lê os documentos finais e
   gera o Pacote Técnico de Implementação (documento + arquivos de código
   reais em tech/).
5. O orquestrador consolida tudo em output/<timestamp>/ e gera um
   resumo_geral.md.

Execução:
    python main.py "Quero criar um produto digital sobre produtividade para empreendedores"
    ou, sem argumento, o script pedirá a ideia via input().
"""

import os
import re
import sys
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()  # carrega variáveis de .env, se existir

from crewai import Crew, Process

from agents import criar_agente_produto, criar_agente_marketing, criar_agente_engenharia
from tasks import criar_task_arquitetura, criar_task_marketing, criar_task_tecnica, MARCADOR_REVISAO
from tools import (
    gerar_html_pagina,
    gerar_fluxo_automacao,
    gerar_esquema_sql,
    gerar_config_deploy,
)

MAX_RODADAS_REVISAO = 2


def obter_ideia_inicial() -> str:
    """Obtém a ideia inicial via argumento de CLI ou via input() interativo."""
    if len(sys.argv) > 1:
        return " ".join(sys.argv[1:]).strip()
    ideia = input(
        "Descreva o tema/segmento do produto digital que deseja criar "
        "(ex.: 'produtividade para empreendedores'): "
    ).strip()
    if not ideia:
        raise SystemExit("É necessário fornecer uma ideia inicial para prosseguir.")
    return ideia


def extrair_secao_revisao(texto_marketing: str) -> str | None:
    """Extrai o conteúdo da seção MARCADOR_REVISAO do plano de marketing,
    se ela existir. Retorna None se o agente não sinalizou necessidade de
    revisão da oferta.
    """
    if MARCADOR_REVISAO not in texto_marketing:
        return None
    trecho = texto_marketing.split(MARCADOR_REVISAO, 1)[1]
    # Corta no próximo cabeçalho de nível 1 ou 2 (##/#), se houver, senão pega tudo.
    proximo_cabecalho = re.search(r"\n#{1,2}\s", trecho)
    if proximo_cabecalho:
        trecho = trecho[: proximo_cabecalho.start()]
    return trecho.strip()


def extrair_nome_produto(doc_produto: str) -> str:
    """Tenta extrair o nome do produto da seção 3 do documento de arquitetura,
    com fallback genérico caso o padrão não seja encontrado.
    """
    match = re.search(r"(?:Nome do [Pp]roduto|nome do produto)[:\-]?\s*\**\s*([^\n]+)", doc_produto)
    if match:
        nome = match.group(1).strip().strip("*").strip()
        return nome[:80] if nome else "Produto Digital"
    return "Produto Digital"


def rodar_crew_unico(agente, task) -> str:
    """Executa uma Crew com um único agente/task e retorna o texto de saída."""
    crew = Crew(agents=[agente], tasks=[task], process=Process.sequential, verbose=True)
    resultado = crew.kickoff()
    return str(resultado)


def gerar_arquivos_tecnicos(pasta_tech: str, nome_produto: str) -> None:
    """Gera fisicamente os artefatos de código do Pacote Técnico (Agente 3),
    usando as implementações puras de tools.py — sem depender do agente ter
    'escrito' código dentro do markdown.
    """
    os.makedirs(pasta_tech, exist_ok=True)
    os.makedirs(os.path.join(pasta_tech, "area_membros"), exist_ok=True)

    # 1. Página de vendas
    with open(os.path.join(pasta_tech, "pagina_vendas.html"), "w", encoding="utf-8") as f:
        f.write(gerar_html_pagina(
            "pagina_vendas",
            nome_produto,
            "A transformação que você precisa, com um método validado e suporte real.",
        ))

    # 2. Landing page de captura
    with open(os.path.join(pasta_tech, "landing_captura.html"), "w", encoding="utf-8") as f:
        f.write(gerar_html_pagina(
            "pagina_captura",
            f"[Grátis] Primeiro passo para {nome_produto}",
            "Baixe agora o material gratuito e comece hoje mesmo.",
        ))

    # 3. Script de automação (Flask simulando webhook + fluxo n8n exportado em JSON)
    automacao_py = '''# -*- coding: utf-8 -*-
"""
automacao.py
Servidor mínimo (Flask) que recebe webhooks de pagamento/checkout e dispara
as automações de boas-vindas e recuperação de carrinho.

ATENÇÃO: a integração real com o gateway (Stripe/Hotmart/Kiwify) e com o
provedor de e-mail (Mailchimp/SendGrid) está MOCKADA nas funções abaixo.
Substitua os corpos das funções `criar_usuario_area_membros` e
`enviar_email` pelas chamadas reais às respectivas APIs, usando as chaves
definidas em variáveis de ambiente (ver .env.example).
"""

import os
from flask import Flask, request, jsonify

app = Flask(__name__)


def criar_usuario_area_membros(email: str, nome: str) -> bool:
    """MOCK: em produção, chamar a API da área de membros para criar o usuário."""
    print(f"[MOCK] Criando usuário na área de membros: {nome} <{email}>")
    return True


def enviar_email(destinatario: str, template: str) -> bool:
    """MOCK: em produção, chamar a API do provedor de e-mail (ex.: Mailchimp/SendGrid)."""
    api_key = os.getenv("EMAIL_API_KEY")
    print(f"[MOCK] Enviando e-mail '{template}' para {destinatario} "
          f"(EMAIL_API_KEY configurada: {bool(api_key)})")
    return True


@app.route("/webhook/pagamento", methods=["POST"])
def webhook_pagamento():
    """Recebe o evento de pagamento do gateway (Stripe/Hotmart/Kiwify)."""
    payload = request.get_json(force=True, silent=True) or {}
    status = payload.get("status")
    email = payload.get("email", "desconhecido@exemplo.com")
    nome = payload.get("nome", "Cliente")

    if status == "aprovado":
        criar_usuario_area_membros(email, nome)
        enviar_email(email, "boas_vindas")
        return jsonify({"ok": True, "acao": "usuario_criado_e_email_enviado"}), 200

    if status == "abandonado":
        enviar_email(email, "recuperacao_carrinho")
        return jsonify({"ok": True, "acao": "email_recuperacao_enviado"}), 200

    return jsonify({"ok": False, "erro": "status desconhecido"}), 400


if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT", "5000")), debug=True)
'''
    with open(os.path.join(pasta_tech, "automacao.py"), "w", encoding="utf-8") as f:
        f.write(automacao_py)

    # 3b. Fluxo de automação em JSON (formato n8n simplificado)
    import json as _json
    fluxo_pagamento = gerar_fluxo_automacao("pagamento_confirmado")
    fluxo_abandono = gerar_fluxo_automacao("abandono_carrinho")
    with open(os.path.join(pasta_tech, "fluxo_automacao_n8n.json"), "w", encoding="utf-8") as f:
        _json.dump({"fluxos": [fluxo_pagamento, fluxo_abandono]}, f, ensure_ascii=False, indent=2)

    # 4. Área de membros (esqueleto simples com JWT no client-side, ilustrativo)
    area_membros_html = f'''<!DOCTYPE html>
<html lang="pt-br">
<head>
  <meta charset="UTF-8" />
  <title>Área de Membros — {nome_produto}</title>
  <style>
    body {{ font-family: Arial, sans-serif; background:#111; color:#eee; margin:0; }}
    .container {{ max-width: 800px; margin: 40px auto; padding: 24px; }}
    .modulo {{ background:#1c1c1c; padding:16px; border-radius:8px; margin-bottom:12px; }}
    .concluido {{ border-left: 4px solid #4caf50; }}
  </style>
</head>
<body>
  <div class="container">
    <h1>Bem-vindo(a) à área de membros de {nome_produto}</h1>
    <div id="lista-modulos"></div>
  </div>
  <script>
    // Placeholder: token JWT deve ser obtido no login e validado no backend.
    const token = localStorage.getItem('jwt_token');
    if (!token) {{
      console.warn('Usuário não autenticado — redirecionar para /login em produção.');
    }}

    // Placeholder: buscar progresso real via API (GET /api/progresso)
    const modulosExemplo = [
      {{ nome: 'Módulo 1 - Fundamentos', concluido: true }},
      {{ nome: 'Módulo 2 - Implementação', concluido: false }},
      {{ nome: 'Módulo 3 - Escala', concluido: false }},
    ];

    const container = document.getElementById('lista-modulos');
    modulosExemplo.forEach(m => {{
      const div = document.createElement('div');
      div.className = 'modulo' + (m.concluido ? ' concluido' : '');
      div.textContent = m.nome + (m.concluido ? ' ✓' : '');
      container.appendChild(div);
    }});
  </script>
</body>
</html>
'''
    with open(os.path.join(pasta_tech, "area_membros", "index.html"), "w", encoding="utf-8") as f:
        f.write(area_membros_html)

    # 5. Esquema de banco de dados
    with open(os.path.join(pasta_tech, "esquema_banco.sql"), "w", encoding="utf-8") as f:
        f.write(gerar_esquema_sql())

    # 6. Instruções de deploy
    plataforma = os.getenv("DEPLOY_PLATAFORMA", "vercel")
    with open(os.path.join(pasta_tech, "deploy.md"), "w", encoding="utf-8") as f:
        f.write(
            f"# Deploy — {nome_produto}\n\n"
            + gerar_config_deploy(plataforma)
            + "\n\n## Variáveis de ambiente necessárias\n\n"
            "- `GATEWAY_API_KEY` — chave do gateway de pagamento (Stripe/Hotmart/Kiwify)\n"
            "- `EMAIL_API_KEY` — chave do provedor de e-mail marketing\n"
            "- `JWT_SECRET` — segredo para assinatura dos tokens da área de membros\n"
            "- `PORT` — porta do servidor Flask de automação (padrão 5000)\n"
        )

    # 7. Testes unitários básicos
    testes_py = '''# -*- coding: utf-8 -*-
"""Testes básicos do webhook de automação (usa o Flask test client)."""
import unittest
from automacao import app


class TestWebhookPagamento(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_pagamento_aprovado_cria_usuario(self):
        resp = self.client.post("/webhook/pagamento", json={
            "status": "aprovado", "email": "teste@exemplo.com", "nome": "Teste"
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["acao"], "usuario_criado_e_email_enviado")

    def test_abandono_dispara_recuperacao(self):
        resp = self.client.post("/webhook/pagamento", json={
            "status": "abandonado", "email": "teste@exemplo.com"
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["acao"], "email_recuperacao_enviado")

    def test_status_desconhecido(self):
        resp = self.client.post("/webhook/pagamento", json={"status": "invalido"})
        self.assertEqual(resp.status_code, 400)


if __name__ == "__main__":
    unittest.main()
'''
    with open(os.path.join(pasta_tech, "test_automacao.py"), "w", encoding="utf-8") as f:
        f.write(testes_py)

    # 8. Dashboard simples de métricas (Python puro, imprime relatório no terminal)
    dashboard_py = '''# -*- coding: utf-8 -*-
"""
dashboard.py
Dashboard simples (linha de comando) para acompanhar métricas do lançamento.
Em produção, substitua `buscar_metricas_mockadas` por uma consulta real ao
banco de dados (ver esquema_banco.sql) ou à API do gateway/e-mail.
"""


def buscar_metricas_mockadas() -> dict:
    """MOCK: métricas ilustrativas do lançamento."""
    return {
        "leads_capturados": 1240,
        "taxa_abertura_email": 0.38,
        "visitantes_pagina_vendas": 3800,
        "vendas_realizadas": 96,
        "faturamento_total": 47952.00,
        "cpl_medio": 4.35,
    }


def exibir_dashboard():
    m = buscar_metricas_mockadas()
    conversao = m["vendas_realizadas"] / m["visitantes_pagina_vendas"] * 100
    print("=" * 50)
    print("DASHBOARD DE LANÇAMENTO")
    print("=" * 50)
    print(f"Leads capturados:          {m['leads_capturados']}")
    print(f"Taxa de abertura de e-mail: {m['taxa_abertura_email']*100:.1f}%")
    print(f"Visitantes pág. de vendas: {m['visitantes_pagina_vendas']}")
    print(f"Vendas realizadas:         {m['vendas_realizadas']}")
    print(f"Taxa de conversão:         {conversao:.2f}%")
    print(f"Faturamento total:         R$ {m['faturamento_total']:.2f}")
    print(f"CPL médio:                 R$ {m['cpl_medio']:.2f}")
    print("=" * 50)


if __name__ == "__main__":
    exibir_dashboard()
'''
    with open(os.path.join(pasta_tech, "dashboard.py"), "w", encoding="utf-8") as f:
        f.write(dashboard_py)


def main():
    ideia_inicial = obter_ideia_inicial()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pasta_saida = os.path.join("output", timestamp)
    os.makedirs(pasta_saida, exist_ok=True)

    agente_produto = criar_agente_produto()
    agente_marketing = criar_agente_marketing()
    agente_engenharia = criar_agente_engenharia()

    print(f"\n=== Iniciando pipeline para a ideia: '{ideia_inicial}' ===\n")

    # ---- Loop de criação/revisão entre Agente 1 e Agente 2 ----
    feedback_revisao = None
    doc_produto = ""
    plano_marketing = ""
    rodada = 1

    while rodada <= MAX_RODADAS_REVISAO:
        print(f"\n--- Rodada {rodada}: Agente 1 (Arquiteto de Produtos Digitais) ---")
        task_produto = criar_task_arquitetura(agente_produto, ideia_inicial, feedback=feedback_revisao)
        doc_produto = rodar_crew_unico(agente_produto, task_produto)

        sufixo = "" if rodada == 1 else f"_v{rodada}"
        with open(os.path.join(pasta_saida, f"produto_arquitetura{sufixo}.md"), "w", encoding="utf-8") as f:
            f.write(doc_produto)

        print(f"\n--- Rodada {rodada}: Agente 2 (Estrategista de Lançamento e Tráfego) ---")
        task_marketing = criar_task_marketing(agente_marketing, doc_produto)
        plano_marketing = rodar_crew_unico(agente_marketing, task_marketing)

        with open(os.path.join(pasta_saida, f"marketing_plano{sufixo}.md"), "w", encoding="utf-8") as f:
            f.write(plano_marketing)

        feedback_revisao = extrair_secao_revisao(plano_marketing)

        if feedback_revisao and rodada < MAX_RODADAS_REVISAO:
            print(f"\n[Orquestrador] Agente 2 sugeriu revisão da oferta. "
                  f"Disparando rodada {rodada + 1} para o Agente 1.")
            rodada += 1
            continue

        if feedback_revisao:
            print("\n[Orquestrador] Limite de rodadas de revisão atingido "
                  "(MAX_RODADAS_REVISAO). Prosseguindo com a última versão.")
        break

    # Garante que os arquivos "finais" (sem sufixo de versão) sempre existam,
    # apontando para a última rodada executada.
    with open(os.path.join(pasta_saida, "produto_arquitetura.md"), "w", encoding="utf-8") as f:
        f.write(doc_produto)
    with open(os.path.join(pasta_saida, "marketing_plano.md"), "w", encoding="utf-8") as f:
        f.write(plano_marketing)

    # ---- Agente 3: Pacote Técnico de Implementação ----
    print("\n--- Agente 3 (Engenheiro de Software Full-Stack) ---")
    task_tecnica = criar_task_tecnica(agente_engenharia, doc_produto, plano_marketing)
    doc_tecnico = rodar_crew_unico(agente_engenharia, task_tecnica)

    with open(os.path.join(pasta_saida, "pacote_tecnico.md"), "w", encoding="utf-8") as f:
        f.write(doc_tecnico)

    nome_produto = extrair_nome_produto(doc_produto)
    pasta_tech = os.path.join(pasta_saida, "tech")
    gerar_arquivos_tecnicos(pasta_tech, nome_produto)

    # ---- Resumo executivo consolidado ----
    consistente = nome_produto.lower() in plano_marketing.lower() if nome_produto != "Produto Digital" else None
    resumo = (
        f"# Resumo Geral do Lançamento — {nome_produto}\n\n"
        f"- Ideia inicial: {ideia_inicial}\n"
        f"- Data de geração: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
        f"- Rodadas de revisão executadas: {rodada}\n"
        f"- Verificação de consistência (nome do produto citado no plano de marketing): "
        f"{'✅ sim' if consistente else '⚠️ não verificado automaticamente' if consistente is None else '❌ não'}\n\n"
        "## Artefatos gerados\n"
        "- `produto_arquitetura.md` — Documento de Arquitetura do Produto (Agente 1)\n"
        "- `marketing_plano.md` — Plano de Marketing Digital (Agente 2)\n"
        "- `pacote_tecnico.md` — Pacote Técnico de Implementação (Agente 3)\n"
        "- `tech/pagina_vendas.html` — Página de vendas\n"
        "- `tech/landing_captura.html` — Landing page de captura\n"
        "- `tech/automacao.py` — Webhook de automação (Flask, mockado)\n"
        "- `tech/fluxo_automacao_n8n.json` — Fluxo de automação exportável para n8n\n"
        "- `tech/area_membros/index.html` — Área de membros (esqueleto)\n"
        "- `tech/esquema_banco.sql` — Esquema de banco de dados\n"
        "- `tech/deploy.md` — Instruções de deploy\n"
        "- `tech/test_automacao.py` — Testes unitários do webhook\n"
        "- `tech/dashboard.py` — Dashboard de métricas (CLI)\n"
    )
    with open(os.path.join(pasta_saida, "resumo_geral.md"), "w", encoding="utf-8") as f:
        f.write(resumo)

    print(f"\n=== Pipeline concluído! Artefatos salvos em: {pasta_saida} ===\n")


if __name__ == "__main__":
    main()

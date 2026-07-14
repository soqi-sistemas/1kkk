# Sistema Multiagente — Criação de Produto Digital de Alta Conversão

Pipeline com 3 agentes autônomos (CrewAI) que colaboram para ideiar, validar,
criar o plano de marketing e implementar tecnicamente um produto digital
(infoproduto, curso, e-book, template, SaaS leve etc.) a partir de uma única
ideia de tema/segmento.

## Arquitetura

```
main.py     → Orquestrador: dispara o pipeline, controla o loop de revisão,
              salva os artefatos e gera o resumo final.
agents.py   → Definição dos 3 agentes (role/goal/backstory/tools/llm).
tasks.py    → Fábricas de Task (descrições dinâmicas por etapa/rodada).
tools.py    → Ferramentas usadas pelos agentes (algumas simuladas — ver nota abaixo).
```

### Agentes

1. **Arquiteto de Produtos Digitais** — cria o `produto_arquitetura.md`
   (persona, promessa, nome, módulos, oferta, diferenciais, script de vendas).
2. **Estrategista de Lançamento e Tráfego** — lê o documento acima e cria o
   `marketing_plano.md` (funil, copy, e-mails, tráfego pago, conteúdo orgânico).
   Se identificar que a oferta precisa de ajuste, sinaliza isso numa seção
   especial e o orquestrador devolve a tarefa ao Agente 1 (até 2 rodadas).
3. **Engenheiro de Software Full-Stack** — lê os dois documentos anteriores e
   gera o `pacote_tecnico.md` + arquivos de código reais em `tech/`
   (página de vendas, landing de captura, webhook de automação em Flask,
   fluxo n8n em JSON, esqueleto de área de membros, schema SQL, testes,
   dashboard de métricas e instruções de deploy).

### Sobre as ferramentas simuladas

Ferramentas que dependeriam de serviços/APIs pagas (busca real na internet,
disparo real de e-mail, gateway de pagamento real) são **funcionais em
Python**, mas retornam dados **heurísticos/simulados** por padrão — isso é
sinalizado explicitamente no retorno de cada uma (`[SIMULAÇÃO — ...]`).

A única integração real opcional já implementada é a busca via
[Serper.dev](https://serper.dev): se `SERPER_API_KEY` estiver definida no
`.env`, a ferramenta `SearchInternet` faz a chamada real; caso contrário,
cai automaticamente para a simulação.

## Instalação

```bash
cd ~/projects/1kkk
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edite o .env e preencha ao menos OPENAI_API_KEY ou ANTHROPIC_API_KEY
```

## Execução

```bash
python main.py "produtividade para empreendedores que trabalham sozinhos"
```

Ou, sem argumento, o script pergunta a ideia interativamente:

```bash
python main.py
```

## Trocando o modelo (LLM)

Por padrão todos os agentes usam `gpt-4o` (requer `OPENAI_API_KEY`). Para
usar Claude, edite `.env`:

```bash
CREW_MODEL_PADRAO=anthropic/claude-3-opus-20240229
```

(requer `ANTHROPIC_API_KEY`). Também é possível definir um modelo diferente
por agente com `CREW_MODEL_AGENTE1`, `CREW_MODEL_AGENTE2`, `CREW_MODEL_AGENTE3`
— útil, por exemplo, para usar um modelo mais barato no Agente 3.

## Saída gerada

Cada execução cria uma pasta `output/<AAAAMMDD_HHMMSS>/` contendo:

```
produto_arquitetura.md         (última versão)
produto_arquitetura_v2.md      (se houve revisão)
marketing_plano.md             (última versão)
marketing_plano_v2.md          (se houve revisão)
pacote_tecnico.md
resumo_geral.md
tech/
  pagina_vendas.html
  landing_captura.html
  automacao.py
  fluxo_automacao_n8n.json
  area_membros/index.html
  esquema_banco.sql
  deploy.md
  test_automacao.py
  dashboard.py
```

## Testando os artefatos técnicos gerados

```bash
cd output/<timestamp>/tech
pip install flask
python -m unittest test_automacao.py
python dashboard.py
```

## Limitações conhecidas / próximos passos

- As chamadas ao LLM (`OPENAI_API_KEY`/`ANTHROPIC_API_KEY`) são reais e
  **geram custo** — não há como simular essa parte, pois é o núcleo do
  raciocínio dos agentes.
- Integrações com gateways de pagamento (Stripe/Hotmart/Kiwify) e provedores
  de e-mail (Mailchimp/SendGrid) estão mockadas em `tech/automacao.py` —
  substitua as funções `criar_usuario_area_membros` e `enviar_email` pelas
  chamadas reais às respectivas APIs antes de usar em produção.
- O loop de revisão é limitado a 2 rodadas (`MAX_RODADAS_REVISAO` em
  `main.py`) para controlar custo/tempo de execução.

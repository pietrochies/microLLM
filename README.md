# Plataforma de Agentes Conversacionais - MVP

MVP academico para a disciplina Engenharia de Software II.

O objetivo e demonstrar uma plataforma simples de agentes conversacionais baseada em microsservicos, com execucao local via Docker Compose e sem dependencia de nuvem.

## Escopo do MVP

Este repositorio implementa a primeira versao funcional da plataforma:

- `agent-service`: ponto principal do agente; recebe a pergunta do usuario, consulta memoria, chama ferramenta e aciona o LLM.
- `llm-gateway`: proxy simples para um modelo local servido pelo Ollama.
- `memory-service`: memoria de conversacao em memoria local, com interface HTTP.
- `tool-registry`: catalogo minimo de ferramentas; inclui calculadora.
- `telemetry-worker`: consumidor de eventos assincronos publicados no RabbitMQ.
- `ollama`: servico local para execucao de modelo de linguagem.

Tambem ficam preparados no `docker-compose.yaml` os servicos de apoio para evolucao do trabalho:

- RabbitMQ para comunicacao assincrona de telemetria.
- Jaeger para observabilidade.

## Como executar localmente

Requisitos:

- Docker
- Docker Compose
- Opcional: Ollama local, caso nao queira usar o container

Subir a plataforma:

```bash
docker compose -f infra/docker-compose.yaml up --build
```

Baixar um modelo no Ollama:

```bash
docker exec -it ollama ollama pull llama3.2:1b
```

Testar o agente:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"conversation_id\":\"demo\",\"message\":\"Quanto e 20 * 7?\"}"
```

## Portas

- Agent Service: `http://localhost:8000`
- LLM Gateway: `http://localhost:8001`
- Memory Service: `http://localhost:8002`
- Tool Registry: `http://localhost:8003`
- Ollama: `http://localhost:11434`
- RabbitMQ Management: `http://localhost:15672`
- Jaeger UI: `http://localhost:16686`

## Fluxo assincrono

A cada chamada bem-sucedida para `POST /chat`, o `agent-service` publica o evento `chat.completed` na fila `agent.telemetry` do RabbitMQ.

O `telemetry-worker` consome essa fila e registra o evento no log do container:

```bash
docker logs -f telemetry-worker
```

## Entregas relacionadas ao enunciado

- Diagrama e decisoes de arquitetura: [docs/architecture.md](docs/architecture.md)
- Relatorio tecnico: [docs/technical-report.md](docs/technical-report.md)
- Evolucao para Kubernetes: [docs/cloud-evolution.md](docs/cloud-evolution.md)
- Plano de entregas: [docs/roadmap.md](docs/roadmap.md)

## Versionamento

Este projeto deve ser mantido em um repositorio GitHub. Sugestao:

```bash
git init
git add .
git commit -m "Cria esqueleto do MVP"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git
git push -u origin main
```

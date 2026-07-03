# Roadmap sugerido

## Entrega 1 - MVP funcional

- `agent-service` recebe mensagem via HTTP.
- `llm-gateway` chama Ollama.
- `tool-registry` executa calculadora.
- `memory-service` salva historico basico.
- Docker Compose sobe os servicos.

## Entrega 2 - Infraestrutura

- Adicionar API Gateway.
- Adicionar Eureka ou documentar substituto leve para descoberta em ambiente Docker.
- Configurar circuit breaker no `agent-service`.

## Entrega 3 - Mensageria

- Publicar eventos de telemetria no RabbitMQ. Concluido no fluxo `chat.completed`.
- Criar consumidor simples para registrar eventos. Concluido com `telemetry-worker`.

## Entrega 4 - RAG e memoria persistente

- Adicionar Redis para curto prazo.
- Adicionar PostgreSQL para longo prazo.
- Adicionar `retrieval-service` com ChromaDB.

## Entrega 5 - Observabilidade e entrega final

- Integrar OpenTelemetry com Jaeger.
- Preparar relatorio tecnico.
- Gravar video de demonstracao.

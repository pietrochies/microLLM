# Arquitetura do MVP

## Objetivo

Construir uma versao minima de uma plataforma de agentes conversacionais com microsservicos, executando localmente e preparada para evoluir para uma arquitetura mais completa.

## Componentes

```mermaid
flowchart LR
    Client[Cliente HTTP] --> Agent[agent-service]
    Agent --> Memory[memory-service]
    Agent --> Tools[tool-registry]
    Agent --> LLM[llm-gateway]
    LLM --> Ollama[Ollama local]
    Agent -. evento chat.completed .-> RabbitMQ[RabbitMQ]
    RabbitMQ -. consome telemetria .-> Telemetry[telemetry-worker]
    Agent -. traces futuros .-> Jaeger[Jaeger]
```

## Responsabilidades

| Servico | Responsabilidade |
| --- | --- |
| `agent-service` | Orquestra o ciclo do agente: recebe mensagem, consulta memoria, executa ferramenta quando aplicavel e solicita resposta final ao LLM. |
| `llm-gateway` | Abstrai o provedor de LLM e conversa com o Ollama por HTTP. |
| `memory-service` | Armazena historico de conversas. No MVP usa memoria local; na evolucao deve usar Redis e PostgreSQL. |
| `tool-registry` | Expõe ferramentas disponiveis para o agente. No MVP implementa calculadora. |
| `telemetry-worker` | Consome eventos de telemetria publicados no RabbitMQ e registra os eventos no log. |
| `RabbitMQ` | Message broker usado no MVP para comunicacao assincrona de telemetria. |
| `Jaeger` | Reservado para rastreamento distribuido na proxima iteracao. |

## Fluxo principal

1. O cliente envia `POST /chat` para o `agent-service`.
2. O `agent-service` registra a mensagem do usuario no `memory-service`.
3. Se a mensagem parecer uma operacao matematica, o agente chama a ferramenta `calculator` no `tool-registry`.
4. O agente envia prompt consolidado para o `llm-gateway`.
5. O `llm-gateway` chama o Ollama local.
6. A resposta final e salva na memoria e devolvida ao cliente.
7. O `agent-service` publica o evento `chat.completed` no RabbitMQ.
8. O `telemetry-worker` consome o evento de forma assincrona e registra no log.

## Decisoes de arquitetura

- Python/FastAPI foi escolhido para acelerar o MVP e reduzir configuracao inicial.
- O `llm-gateway` isola o restante da plataforma do provedor de LLM.
- A memoria com armazenamento em processo e intencionalmente simples; ela demonstra contrato HTTP e pode ser substituida por Redis/PostgreSQL.
- O RabbitMQ foi usado para telemetria assincrona, evitando bloquear a resposta ao usuario.
- O Docker Compose e o ambiente principal de execucao local.

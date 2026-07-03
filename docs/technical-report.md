# Relatorio tecnico - Plataforma de Agentes Conversacionais

## 1. Introducao

Este projeto implementa um MVP de uma plataforma de agentes conversacionais baseada em microsservicos. O objetivo e demonstrar, em ambiente local, uma arquitetura capaz de receber uma solicitacao de usuario, orquestrar um ciclo simples de agente, consultar uma ferramenta externa, acionar um modelo de linguagem local e registrar eventos de telemetria de forma assincrona.

A solucao foi projetada para executar com Docker Compose, sem depender de recursos de nuvem. A evolucao para producao em nuvem e Kubernetes e discutida neste relatorio como etapa posterior.

## 2. Escopo implementado no MVP

O MVP contempla os seguintes componentes:

| Componente | Funcao |
| --- | --- |
| `agent-service` | Recebe chamadas de chat, coordena memoria, ferramenta e LLM. |
| `llm-gateway` | Encapsula o acesso ao Ollama e evita acoplamento direto entre agente e provedor de LLM. |
| `memory-service` | Armazena historico de conversacao em memoria local. |
| `tool-registry` | Expoe ferramentas que podem ser chamadas pelo agente, incluindo calculadora. |
| `telemetry-worker` | Consome eventos de telemetria publicados no RabbitMQ. |
| `RabbitMQ` | Message broker para comunicacao assincrona. |
| `Ollama` | Execucao local do modelo de linguagem. |
| `Jaeger` | Servico preparado para evolucao da observabilidade. |

O fluxo principal e:

1. O usuario envia uma requisicao para `POST /chat`.
2. O `agent-service` registra a mensagem no `memory-service`.
3. Quando identifica uma expressao matematica, chama a calculadora do `tool-registry`.
4. O `agent-service` envia o contexto para o `llm-gateway`.
5. O `llm-gateway` chama o Ollama local.
6. O `agent-service` salva a resposta e retorna ao usuario.
7. O `agent-service` publica o evento `chat.completed` no RabbitMQ.
8. O `telemetry-worker` consome o evento e registra no log.

## 3. Decisoes de arquitetura e justificativas

### 3.1 Microsservicos

A plataforma foi separada em servicos pequenos para refletir o enunciado do trabalho e permitir evolucao independente. Mesmo em um MVP, essa separacao ajuda a demonstrar contratos HTTP, responsabilidades claras e possibilidade de escalar componentes separadamente.

Trade-off: microsservicos aumentam a complexidade de configuracao e execucao, mas deixam o projeto mais alinhado com o objetivo academico de estudar comunicacao entre servicos, containerizacao e resiliencia.

### 3.2 FastAPI nos servicos do MVP

Foi escolhido Python com FastAPI para acelerar a implementacao e reduzir o custo inicial de configuracao. A escolha favorece produtividade, clareza do codigo e facilidade de integracao com bibliotecas de IA.

Trade-off: Spring Boot teria maior aderencia a parte das tecnologias sugeridas no enunciado, especialmente Eureka e Spring Cloud Gateway. Para o MVP, a prioridade foi entregar um fluxo funcional em pouco tempo. A arquitetura ainda permite substituir ou adicionar servicos em Spring no futuro.

### 3.3 LLM Gateway

O `llm-gateway` foi criado para isolar o restante da plataforma do provedor de modelo de linguagem. Hoje ele usa Ollama local, mas poderia ser adaptado para LiteLLM, OpenAI, Azure OpenAI ou outro provedor.

Justificativa: esse isolamento reduz acoplamento e facilita testes, troca de modelo e evolucao para nuvem.

### 3.4 Ollama local

Ollama foi usado para cumprir o requisito de execucao local sem dependencia de nuvem. O modelo `llama3.2:1b` foi escolhido por ser leve o suficiente para execucao em maquina local.

Trade-off: modelos locais reduzem custo e dependencia externa, mas podem ser mais lentos e menos capazes que modelos maiores executados em infraestrutura especializada.

### 3.5 Memoria simplificada

O `memory-service` armazena historico em memoria de processo. Essa decisao simplifica o MVP e foca no contrato entre servicos.

Trade-off: os dados sao perdidos quando o container reinicia. Em producao, esse componente deve ser substituido ou complementado por Redis para memoria curta e PostgreSQL para historico persistente.

### 3.6 Tool Registry

O `tool-registry` concentra ferramentas que o agente pode invocar. No MVP, foi implementada uma calculadora segura baseada em parser de expressoes, evitando uso de `eval`.

Justificativa: demonstra o ciclo agentico raciocinio -> acao -> observacao sem depender de uma ferramenta externa complexa.

### 3.7 RabbitMQ para telemetria assincrona

O RabbitMQ foi usado para publicar eventos `chat.completed` sem bloquear a resposta ao usuario. O `telemetry-worker` consome os eventos e registra no log.

Justificativa: esse fluxo demonstra comunicacao assincrona real entre servicos, desacoplando o produtor do consumidor.

Trade-off: adiciona mais um componente operacional, mas prepara a arquitetura para eventos de auditoria, metricas, ingestao de documentos e notificacoes entre agentes.

### 3.8 Docker Compose

Docker Compose foi usado como ambiente local principal. Ele permite iniciar todos os servicos com um unico comando e reproduzir a demo em outra maquina.

Trade-off: Compose e adequado para desenvolvimento e demonstracao, mas nao oferece os mesmos recursos de escalabilidade, recuperacao automatica e gerenciamento de segredo que Kubernetes.

## 4. Analise de trade-offs

| Decisao | Beneficio | Custo ou limitacao |
| --- | --- | --- |
| Microsservicos | Separacao de responsabilidades e aderencia ao enunciado. | Mais containers, rede e configuracao. |
| FastAPI | Implementacao rapida e simples. | Menor aderencia a Eureka/Spring Cloud sugeridos. |
| Ollama local | Sem custo de nuvem e sem API key. | Desempenho limitado em CPU local. |
| Memoria em processo | Simples para MVP. | Perda de dados ao reiniciar. |
| RabbitMQ | Comunicacao assincrona real. | Mais uma dependencia operacional. |
| Docker Compose | Execucao local simples. | Nao substitui orquestracao de producao. |

## 5. Dificuldades encontradas

Durante a execucao local, surgiram dificuldades relacionadas ao ambiente:

- Docker nao estava inicialmente disponivel no PATH do terminal.
- Docker Desktop dependia da instalacao/atualizacao do WSL no Windows.
- O primeiro download da imagem do Ollama e do modelo local demorou mais que os demais servicos.
- O PowerShell interpreta `curl` como alias de `Invoke-WebRequest`, exigindo uso de `Invoke-RestMethod` ou `curl.exe`.
- A resposta do modelo local apresentou latencia perceptivel, comportamento esperado para execucao local sem infraestrutura especializada.
- Houve caracteres acentuados exibidos de forma incorreta no terminal, indicando diferenca de encoding na visualizacao.

Essas dificuldades foram consideradas aceitaveis para um MVP local e foram documentadas para facilitar reproducao.

## 6. Evolucao para producao em nuvem

Para adaptar a arquitetura a um ambiente de producao em nuvem, alguns componentes precisariam ser substituidos, persistidos ou escalados.

### 6.1 Componentes que exigem substituicao ou evolucao

| Componente atual | Evolucao recomendada |
| --- | --- |
| `memory-service` em memoria | Redis para curto prazo e PostgreSQL gerenciado para historico persistente. |
| Ollama local | Ollama com GPU em nos dedicados, modelo hospedado em infraestrutura propria ou provedor externo de LLM. |
| Logs locais do `telemetry-worker` | Centralizacao em stack de logs, metricas e traces. |
| Variaveis no Compose | `ConfigMap` e `Secret` no Kubernetes. |
| Docker Compose | Kubernetes com Deployments, Services, Ingress e autoscaling. |
| Jaeger apenas preparado | Instrumentacao OpenTelemetry nos servicos. |

### 6.2 Escalabilidade

Os primeiros componentes a escalar seriam:

- `agent-service`, por receber as chamadas dos usuarios.
- `llm-gateway`, por centralizar acesso ao modelo.
- `tool-registry`, caso passe a hospedar ferramentas mais custosas.
- `telemetry-worker`, caso o volume de eventos cresca.

O `memory-service` exigiria cuidado especial, pois multiplas replicas nao poderiam manter estado apenas em memoria local. Por isso, a persistencia deveria ser movida para Redis/PostgreSQL antes de escalar horizontalmente.

### 6.3 Resiliencia

Em producao, a plataforma deveria incluir:

- Timeouts padronizados entre servicos.
- Circuit breaker no `agent-service` para falhas do `llm-gateway`.
- Retry com limite para operacoes transientes.
- Dead-letter queue no RabbitMQ para eventos que falham repetidamente.
- Health checks e readiness checks.
- Fallback claro quando o modelo de linguagem estiver indisponivel.

### 6.4 Seguranca

Para uso em nuvem, seria necessario adicionar:

- Autenticacao no API Gateway.
- Controle de acesso entre servicos.
- TLS na entrada externa.
- Secrets para credenciais.
- Politicas de rede entre namespaces.
- Sanitizacao de entradas enviadas para ferramentas.
- Politica de retencao para historico de conversas.

## 7. Alteracoes necessarias para Kubernetes

Para executar em um cluster Kubernetes, seriam necessarios os seguintes artefatos e ajustes:

1. Criar uma imagem Docker versionada para cada servico e publica-la em um registry.
2. Criar um `Deployment` para cada componente da aplicacao: `agent-service`, `llm-gateway`, `memory-service`, `tool-registry` e `telemetry-worker`.
3. Criar um `Service` Kubernetes para expor cada componente internamente.
4. Criar um `Ingress` ou API Gateway para expor o `agent-service` externamente.
5. Definir `ConfigMap` para configuracoes como URLs internas, nomes de filas e modelo usado.
6. Definir `Secret` para credenciais de RabbitMQ, banco de dados e eventuais provedores externos.
7. Adicionar `readinessProbe` e `livenessProbe` usando os endpoints `/health`.
8. Configurar Redis e PostgreSQL, preferencialmente como servicos gerenciados da nuvem.
9. Configurar RabbitMQ com persistencia, credenciais e, se necessario, alta disponibilidade.
10. Avaliar execucao do Ollama em nos com GPU ou substituicao por provedor de LLM externo.
11. Configurar Horizontal Pod Autoscaler para componentes stateless.
12. Integrar OpenTelemetry, Prometheus/Grafana ou Jaeger para observabilidade.
13. Criar pipeline de CI/CD para build, testes e deploy.

## 8. Conclusao

O MVP demonstra os principais elementos pedidos no trabalho: microsservicos, execucao local com Docker Compose, agente conversacional, LLM local via Ollama, ferramenta externa, memoria de conversacao e comunicacao assincrona via RabbitMQ.

A solucao ainda nao e uma plataforma pronta para producao, mas estabelece uma base coerente para evolucao. Os principais proximos passos seriam persistencia real de memoria, observabilidade instrumentada, circuit breaker formal, API Gateway, RAG e manifests Kubernetes.


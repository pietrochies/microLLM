# Evolucao para producao em nuvem

Para executar em Kubernetes, a plataforma precisaria das seguintes alteracoes:

- Criar `Deployment` e `Service` para cada microsservico.
- Substituir armazenamento em memoria do `memory-service` por Redis e PostgreSQL gerenciados ou implantados no cluster.
- Configurar `Ingress` ou API Gateway de nuvem para entrada externa.
- Usar `ConfigMap` e `Secret` para variaveis de ambiente e credenciais.
- Adicionar probes de saude: `readinessProbe` e `livenessProbe`.
- Configurar escalabilidade horizontal para `agent-service`, `llm-gateway` e `retrieval-service`.
- Avaliar GPU ou provedor externo para LLM em producao, pois Ollama local em container pode nao ser suficiente para carga real.
- Persistir dados de ChromaDB/Qdrant, PostgreSQL e RabbitMQ em volumes adequados.
- Centralizar logs, metricas e traces com stack de observabilidade.

## Trade-offs

- Kubernetes aumenta escalabilidade e resiliencia, mas tambem aumenta complexidade operacional.
- LLM local reduz custo e dependencia externa, mas pode ter desempenho menor que servicos gerenciados.
- Microsservicos permitem evolucao independente, mas exigem mais disciplina de contratos, testes e observabilidade.


# Guia rapido de GitHub

## Criar repositorio

1. Entre no GitHub.
2. Crie um repositorio vazio.
3. Nao marque a opcao de criar README, porque este projeto ja possui um.

## Enviar este projeto

Na raiz do projeto:

```bash
git init
git add .
git commit -m "Cria esqueleto do MVP"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git
git push -u origin main
```

## Fluxo sugerido para o grupo

- `main`: versao estavel.
- `feature/agent-service`: evolucao do agente.
- `feature/memory-service`: memoria persistente.
- `feature/infra`: Docker, observabilidade e mensageria.
- Pull requests para revisar antes de juntar na `main`.

##alterei algo
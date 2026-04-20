# Plano de Reconstrução do Motor Evolutivo (Fim do Popen e Fim Mocks)

Atendendo ao veto da Diretoria sobre o `Popen` (processo rodando no escuro) e a necessidade de observabilidade robusta no Render, trago um plano de engenharia de software definitivo.

## Passo 1: Governança Institucional Física
Muitos dos artefatos do assistente costumam ficar ocultos. Faremos a adesão estrita ao Blueprint implantando os três arquivos mestres de governança NA RAIZ DE `C:/Projetos/IGTR/`:
- `task_principal.txt`
- `implementation_plan.md`
- `walkthrough.md`
Isso garantirá a leitura nativa pelo seu sistema.

## Passo 2: Reconstrução do Evolution Engine (Lotes Observáveis)
O atual `src/workers/evolution_slave.py` iterava sobre os 68 ativos de uma vez, impedindo atualizações parciais do banco na interface enquanto rodava, e forçando o uso do obscuro `Popen` para não travar a aplicação principal.

### Arquitetura Proposta: Batch-Step Processor
- Irei refatorar completamente o motor (`src/workers/evolution_slave.py` ou criar `evolution_worker.py`), para processar de forma iterativa **apenas 1 ativo pendente da Onda por vez**.
- A tabela `evolution_jobs` (ou `evolution_waves`) receberá a quantidade "X/2720" realística em log.
- O worker imprimirá a infraestrutura local (ex: detecção de Hardware N de Cores / GPU via `os.cpu_count()` e `torch.cuda.is_available()`).
- O Front-end não "travará", pois o disparador pode acionar "Batch Step", ou um CRON job chamará o Worker para avançar 1 passo por vez.

## Passo 3: Limpeza Completa de Mocks
A pesquisa acusou hardcodes residuais graves inibindo o status **GO** definitivo:
- Em `evolution_slave.py`: A linha `briefing_svc.compile_briefing(..., {"sector": "MOCK"})` enviando contexto de indústria errado para a IA.
- Em `gemini_consultant.py`: Seção de "Modo mock governança".
**Ação Cirúrgica:** Eliminaremos **TODOS** os resquícios detectados de bypass nos serviços de IA e de Briefing, ligando-os ao banco real.

## Passo 4: Teste E2E e SHADOW Adapter
O arquivo `daily_report_generator.py` funciona hoje como o gerador de relatórios e disparador assíncrono para o Telegram (Make).
- Substituirei ou renomearei isso para que cumpra seu pedido de `scripts/force_daily_run.py`.
- Rodaremos a malha completa para disparar um alerta pelo Telegram provando a subida da Rede e o "Render Proof".

## User Review Required
> [!IMPORTANT]
> Diretor, para executar o Passo 2 de Lote, cada onda deverá manter o progresso `current_asset_index` dentro do job. Posso confirmar que a criação da tabela local `evolution_waves` registrará esse avanço de lote sem corromper as APIs e que os 3 novos arquivos de raiz governamental estão adequados? Aguardo o GO.

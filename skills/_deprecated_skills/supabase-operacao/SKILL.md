# SKILL: supabase-operacao

**Papel**: Skill de Definição da Camada P (Supabase). Gere o repositório principal e permanente do sistema.  
**Robustez**: Alta. O Supabase sustenta garantias ACID reais através do PostgreSQL subjacente.  
**Limitações**: No free-tier, limitam-se operações simultâneas extensas sob forte concorrência e disco (500MB max default).

---

## 1. Topologia de Dados do CLIMB (Regra de Trânsito Híbrido)
A relação do Supabase sob esta skill é de absoluta governança de eliminação de dados contra o Make.
- **Gravação Inicial**: Dados são capturados e gravados FIRST no Make Data Store (Camada T).
- **Consolidação (Camada P)**: Secundariamente, são injetados (Persistidos) no Supabase.
- **Regra de Expurgo**: Nunca deletar ou limpar registros em tabelas nativas ou tabelas Make sem a contra-confirmação criptográfica (ou ID check `200 OK`) retornado pelo banco do Supabase, confirmando o sucesso na extração.

## 2. Idempotência e Concorrência
- Operações de escrita massivas e repetitivas devem usar blocos `UPSERT (ON CONFLICT)`.
- Recomenda-se utilizar um *Hash Único* ou *Source Protocol ID* (`source_id`) que não varie, para assegurar atualizações em vez de inflacionar o BD com duplicação em caso de retry acionado pela Camada T.

## 3. Avaliação Periódica da Qualidade (Free Tier)
Não criar índices ou lógicas que inflacionem o espaço local rapidamente.
- Utilize logs em Supabase Table-Level apenas com retenção definida (política de TTL limitando rows em X semanas) ou exportando logs operacionais volumosos para a Camada T (para evitar o hard limit de DB Disk Size do SaaS).
- Identifique, avise o cliente e planeje "Mover para o plano PRO/Camadas Maiores" ao detectar gargalos que a simples otimização de script não resolva.

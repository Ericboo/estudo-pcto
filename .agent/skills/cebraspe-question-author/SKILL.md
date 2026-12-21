---
name: cebraspe-question-author
description: Regras técnicas e estilísticas extraídas de 1.862 questões reais do Cebraspe (2020–2026) para elaborar questões autorais indistinguíveis de provas reais da banca (Múltipla Escolha A–E e Certo/Errado) para o Portal de Estudos PC-TO. Uso OBRIGATÓRIO sempre que criar qualquer questão autoral.
---

# Skill — Elaboração de Questões Estilo Cebraspe (Teste Cego)

> **Objetivo:** toda questão autoral criada para o Portal de Estudos PC-TO deve passar no **teste cego** — o estudante (sem ver badges de banca ou "Autoral") **não** deve conseguir distinguir se a questão veio de uma prova real do Cebraspe ou se foi criada pela IA.

---

## 1. Quando criar questão autoral (Fluxo Obrigatório de 3 Etapas)
Antes de escrever qualquer questão autoral, siga rigorosamente o fluxo sobre o banco local curado (`C:\Users\eric_\OneDrive\Documents\.EU\provas\banco_pcto_2026\json_por_materia\*.json`):
1. **Etapa 1 — Existe questão real?** Se houver ao menos uma questão real do tema no banco local (com `tem_imagem: false`), **use a real primeiro**. Se não houver nenhuma, crie autoral.
2. **Etapa 2 — Cobertura de gaps:** se houver questões reais, verifique se elas cobrem bem todos os subtópicos/pegadinhas do assunto. Onde sobrar gap (ou novidade legislativa/estadual TO), crie autoral cirúrgica para aquele gap.
3. **Etapa 3 — Espalhamento nos dias:** verifique se há volume satisfatório para distribuir o assunto pelos dias de questões conforme sua importância/incidência (ex.: se um assunto muito cobrado só teve questão para o Dia 1 em uma matéria de 8–10 dias, complemente com autorais).

---

## 2. Os 5 Mandamentos do DNA Cebraspe (Calibrado em 1.862 Questões Reais)

### Mandamento 1 — UM ÚNICO MICROTEMA POR QUESTÃO (Regra Anti-Salada!)
- **PROIBIDO** misturar 3 ou 4 temas diferentes nas alternativas A–E de uma mesma questão (ex.: A fala de licitação, B de improbidade, C de autarquia, D de responsabilidade civil). Isso facilita a eliminação e denuncia que a questão é autoral!
- **OBRIGATÓRIO:** todas as 5 alternativas (ou o item C/E) devem girar em torno de **UM ÚNICO microtema** (ex.: só *decisão coordenada* na Lei 9.784/99; só *encampação vs. caducidade*; só *aplicação da lei processual no tempo*; só *regras de prisão temporária*).

### Mandamento 2 — FALSEAMENTO CIRÚRGICO DE UM ÚNICO PONTO
- Em vez de escrever 2 ou 3 erros grosseiros numa alternativa, torne cada distrator **90% verdadeiro e literal**, falseando **APENAS UM elemento**:
  - Troca de sujeito/competência (ex.: *delegado* em vez de *juiz*; *União* em vez de *ente federativo*);
  - Troca de marco temporal/prazo (ex.: *recebimento* em vez de *oferecimento*; *90 dias* em vez de *2 meses*; *ciência do fato* em vez de *ocorrência do fato*);
  - Supressão ou inversão de exceção (ex.: apagar *"salvo comprovada má-fé"*, *"exceto"*, *"em regra"*);
  - Troca de termo técnico vizinho (ex.: *impedimento* × *suspeição*; *dispensável* × *inexigível*; *prescinde* × *exige*).

### Mandamento 3 — SIMETRIA DE TAMANHO E TOM (Média Real: ~80–140 caracteres/opção!)
- Na análise das 542 questões Múltipla Escolha reais do Cebraspe, a média real é **~260 caracteres no enunciado** e **~83 caracteres por alternativa**!
- **PROIBIDO** deixar a alternativa correta visivelmente mais longa, mais completa ou mais "explicadinha" que as 4 erradas (vício clássico de IA!).
- Mantenha todas as 5 alternativas com **comprimento parecido** e **mesma estrutura sintática**.
- **NUNCA** coloque parênteses didáticos, mnemônicos (`CO-FI-FO`, `RIPS`, `P-C-C-L-D`), setas (`→`), emojis ou explicações dentro do enunciado ou das alternativas. Isso vai **somente** no campo `explanation`!

### Mandamento 4 — USE OS 4 ARQUÉTIPOS REAIS DA BANCA
Alterne entre os 4 formatos mais usados pelo Cebraspe em provas policiais (2020–2026):
1. **Caso Hipotético + Consequência (MC ou C/E):**
   - *MC:* `"Determinado servidor público estadual, ocupante de cargo efetivo, ... Nessa situação hipotética, à luz da Lei n.º X, assinale a opção correta."`
   - *C/E:* `"Situação hipotética: João, policial civil, ... Assertiva: Nessa situação, ..."` *(137 ocorrências no banco real!)*
2. **Completar Conceito / Frase Curta (MC seca):**
   - `"A manifestação da vontade do Estado por meio de uma unidade que congrega atribuições exercidas pelos agentes públicos corresponde à teoria"` → `A) da imputação. / B) da responsabilidade. / C) do órgão. / D) da representação. / E) da outorga.`
3. **Julgamento de Itens I, II, III e IV (MC combinatória — clássico PC-PE 2024):**
   - `"Acerca de [microtema], julgue os itens a seguir.\nI ...\nII ...\nIII ...\nIV ...\nAssinale a opção correta."` → `A) Apenas o item I está certo.` / `B) Apenas os itens I e III estão certos.` etc.
4. **Normativo / Jurisprudencial Direto (MC ou C/E):**
   - `"No que se refere a [microtema único], assinale a opção correta à luz da jurisprudência dos tribunais superiores."`

### Mandamento 5 — VOCABULÁRIO REAL DO CEBRASPE (COMUM + EXCEPCIONAL)
Use naturalmente o registro formal da banca e inclua periodicamente **palavras excepcionais** que o candidato precisa reconhecer na hora da prova:
- **Aberturas padrão:** `À luz de...`, `No que se refere a...`, `No que diz respeito a...`, `Acerca de...`, `Com relação a...`, `Considerando...`, `Suponha que...`, `Determinado [agente/órgão]...`, `Nessa situação,...`, `Nesse caso,...`, `Assinale a opção correta.`
- **Operadores de restrição e concessão (use tanto em itens CERTOS quanto em ERRADOS para o aluno não chutar por palavra-chave!):** `apenas`, `somente`, `exclusivamente`, `ainda que`, `mesmo que`, `independentemente de`, `em regra`, `salvo se`, `ressalvado`, `contudo`, `entretanto`, `não obstante`.
- **Vocabulário técnico/excepcional do Cebraspe (para treinar o olho do Eric!):**
  - `prescinde` (= **dispensa**, não precisa!) × `não prescinde` / `imprescindível` (= **exige**, indispensável!)
  - `defeso` (= **proibido / vedado**)
  - `inobstante` / `não obstante` (= apesar de)
  - `consoante` (= conforme / de acordo com)
  - `adstrito` (= limitado / restrito a)
  - `enseja` / `acarreta` (= provoca / resulta em)
  - `facultado` (= permitido, não obrigatório)
  - `mormente` (= principalmente / sobretudo)
  - `precípuo` (= principal / essencial)
  - `coaduna-se` (= compatibiliza-se / harmoniza-se)

---

## 3. Conferência Obrigatória Antes de Gravar
1. **Conferir na lei seca local** (`C:\Users\eric_\OneDrive\Documents\.EU\leis\`) todo artigo, prazo ou exceção citado — **zero chute** entre lei federal e lei estadual do TO.
2. **Comentário (`explanation`) completo e cirúrgico:** explique por que a correta está certa (com artigo/súmula) e aponte o **único ponto exato** que falseia cada distrator.
3. **Sem revelar autoria no enunciado/alternativas:** nunca escrever "segundo o caderno" ou "conforme vimos na aula".

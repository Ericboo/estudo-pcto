#!/usr/bin/env python3
"""
Substitui a matéria 'portugues' em src/data/seedData.json com o processamento
completo do Documento Escaneado 2.pdf (aulas 30/11, 01/12 e 02/12/2026),
incluindo todas as categorias de conjunções, itens i>, 7 Tabelas Flash,
2 Treinos de Memorização e 30 questões (reais Cebraspe + autorais nível Perito).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_PATH = ROOT / "src" / "data" / "seedData.json"


def build_portugues_subject():
    envios = [
        "1º envio (30/11/2026 · Caderno): Vocabulário, parônimos, formas variantes, PROSA × CISSO, transitividade verbal",
        "2º envio (01/12/2026 · Caderno + complemento completo): Conjunções (todas as 5 coordenativas + 9 subordinativas adverbiais), à medida que × na medida em que, palavras denotativas, concordância com porcentagem, partícula apassivadora, verbo fazer temporal",
        "3º envio (02/12/2026 · Caderno): Verbos causativos (deixar/mandar/fazer), elipse, zeugma (vírgula vicária), assíndeto, paralelismo e multívoca/polissêmica",
    ]

    topic_codes = {
        "A": "Conjunções e conectivos (todas as categorias + reescrita)",
        "B": "Vocabulário, parônimos e palavras difíceis (Cebraspe)",
        "C": "PROSA × CISSO, pronome relativo, adjetivas e pontuação",
        "D": "Transitividade, partícula SE (PA × IIS), concordância, fazer temporal e causativos",
        "E": "Elipse, zeugma (vírgula vicária), assíndeto, paralelismo e palavras denotativas",
    }

    summary_sections = [
        {
            "id": "pt-sec-01",
            "order": 1,
            "title": "1. Vocabulário, Parônimos e Palavras 'Difíceis' da Cebraspe",
            "markdown": """### Vocabulário direto do caderno (30/11 a 02/12)

| Palavra | Significado | Exemplo / Nota de prova |
| --- | --- | --- |
| **Respectivamente** | Na ordem citada | "Ana e Rui tiraram 9 e 8, respectivamente" |
| **Defeso** | Proibido, vedado | "É **defeso** ao perito divulgar o laudo" |
| **Sucedâneo** | Substituto (que vem no lugar de) | "Cópia informal não serve de **sucedâneo**" (≠ consequência!) |
| **Concomitantemente** | Ao mesmo tempo, simultaneamente | "Os exames ocorreram **concomitantemente**" |
| **Escorreita** | Correta, impecável, sem erros | "Redação **escorreita**" |
| **Erudita** | Culta, instruída, letrada | "Linguagem **erudita**" |
| **Adágio** | Dito popular, provérbio, máxima | "Segundo o antigo **adágio**..." |
| **Imperioso** | Urgente, indispensável, obrigatório | "É **imperioso** preservar o local de crime" |
| **Multívoca** | **Polissêmica** (vários sentidos) | Palavra com múltiplos significados conforme o contexto |

### Parônimos (palavras parecidas com significados diferentes)

| Par | Significado A | Significado B |
| --- | --- | --- |
| **Retificar × Ratificar** | **Retificar** = corrigir, consertar | **Ratificar** = confirmar, validar |
| **Eminente × Iminente** | **Eminente** = célebre, ilustre, notório, elevado | **Iminente** = prestes a acontecer |
| **Incipiente × Insipiente** | **Incipiente** = iniciante, principiante (com **C** de *começo*) | **Insipiente** = sem sabedoria, ignorante (com **S** de *sem saber*) |
| **Desapercebido × Despercebido** | **Desapercebido** = desprevenido, desprovido | **Despercebido** = não notado, que passou sem ser visto |

> ✏️ **Correção do caderno (eminentemente):** no caderno saiu *"prestes, totalmente"*. **Eminentemente** significa **em alto grau / por excelência / sobremaneira** (ex.: *"função eminentemente técnica"*). Quem significa *"prestes a acontecer"* é **iminente**.

> ✏️ **Atenção (desapercebida × despercebida):** embora alguns dicionários registrem uso sinônimo, em prova da Cebraspe/FGV trate **despercebido** = *não notado* e **desapercebido** = *desprevenido*.

### 🆕 `i>` Palavras "difíceis" que a Cebraspe mais cobra

| Palavra | Significado em prova | Pegadinha comum |
| --- | --- | --- |
| **Precípuo** | Principal, essencial, primordial | Não é "precipitado" |
| **Prescindir (de)** | **Dispensar**, abrir mão | **Imprescindível** = indispensável (o oposto!) |
| **Corroborar** | Confirmar, reforçar, dar suporte | Não é "colaborar" |
| **Mitigar** | Amenizar, atenuar, suavizar | — |
| **Obstar** | Impedir, dificultar, criar obstáculo | — |
| **Ensejar** | Possibilitar, dar margem a, ocasionar | — |
| **Elidir** | Eliminar, suprimir | — |
| **Inexorável** | Inevitável, implacável, inflexível | — |
| **Inócuo** | Inofensivo, sem efeito, inútil | — |
| **Anuir** | Concordar, consentir | — |
| **Peremptório** | Definitivo, categórico, terminante | — |
| **Premente** | Urgente, inadiável (= imperioso) | — |
| **Tácito** | Implícito, subentendido (sem precisar dizer) | Oposto de *expresso* |
| **Sobremaneira** | Excessivamente, em alto grau | — |

### `i>` Formas variantes (ambas corretas na norma culta)
Diferente dos parônimos, **formas variantes** têm grafias diferentes e o **mesmo significado**:
- **cota / quota** · **percentual / porcentual** · **catorze / quatorze** · **flecha / frecha** · **louro / loiro** · **bêbado / bêbedo** · **cociente / quociente** · **maquiagem / maquilagem**.""",
        },
        {
            "id": "pt-sec-02",
            "order": 2,
            "title": "2. Mnemônicos PROSA × CISSO (o 'QUE' na Cebraspe)",
            "markdown": """Uma das cobranças nº 1 da Cebraspe é classificar a palavra **"que"** e testar a pontuação ao redor dela.

| Mnemônico | Classe do "QUE" | Tipo de oração | Teste infalível | Exemplo |
| --- | --- | --- | --- | --- |
| 🧠 **PROSA** | **P**ronome **R**elativo | **O**ração **S**ubordinada **A**djetiva | Troca por **o qual / a qual** | *"O laudo **que** (= o qual) entreguei sumiu."* |
| 🧠 **CISSO** | **C**onjunção **I**ntegrante | **O**ração **S**ubordinada **S**ubstantiva | Troca a oração inteira por **"ISSO"** | *"Quero **que venha**"* → *"Quero **ISSO**"* |

### Oração Adjetiva Explicativa × Restritiva (a vírgula manda!)

| Aspecto | Explicativa | Restritiva |
| --- | --- | --- |
| Pontuação | **Isolada** (`, ,` · `– –` · `( )`) | **Sem** vírgula |
| Sentido | Acrescenta info sobre **todos** | **Delimita** um grupo dentro do conjunto |
| Exemplo | *"Os peritos, que chegaram cedo, iniciaram o exame."* (**todos** chegaram cedo) | *"Os peritos que chegaram cedo iniciaram o exame."* (**só** os que chegaram cedo) |

> ⚠️ **Pegadinha Cebraspe:** *"A supressão das vírgulas manteria a correção gramatical **e o sentido** do texto"* → em regra **ERRADO** (fica gramatical, mas muda de explicativa para restritiva, alterando o sentido).""",
        },
        {
            "id": "pt-sec-03",
            "order": 3,
            "title": "3. Conjunções Coordenativas (COMPLETO — 5 categorias)",
            "markdown": """A professora passou parte das categorias no quadro; aqui estão **todas as 5 coordenativas** para fechar o assunto.

| Categoria | Ideia | Principais conectivos | Pegadinha / Observação |
| --- | --- | --- | --- |
| **1. Aditivas** 🆕 | Soma, acréscimo | *e, nem (= e não), não só... mas também, bem como, ademais* | *"E"* pode ter valor adversativo (*"Estudou muito **e** não passou"* = mas) |
| **2. Adversativas** | Oposição, contraste, ressalva | *mas, porém, contudo, todavia, entretanto, no entanto, não obstante* | **Não** podem ser trocadas livremente por concessivas (*embora/conquanto*) sem ajustar o verbo! |
| **3. Alternativas** 🆕 | Escolha, exclusão ou alternância | *ou, ou... ou, ora... ora, já... já, quer... quer, seja... seja* | Vírgula obrigatória antes dos pares repetidos (*"Ora ri, ora chora"*) |
| **4. Conclusivas** | Conclusão, consequência lógica | *logo, portanto, por conseguinte, **destarte**, **dessarte**, desse modo, assim, **pois** (após o verbo)* | ⚠️ **POIS posposto ao verbo** (entre vírgulas) = **conclusivo** (*"Estudou; será, **pois**, aprovado"*) |
| **5. Explicativas** 🆕 | Justificativa, motivo (geralmente após imperativo ou afirmação) | *porque, que, porquanto, **pois** (antes do verbo)* | *"Venha logo, **que** vai chover."* |

> ✏️ **Correção do caderno (entrementes):** no caderno apareceu *"entremente"* nas adversativas. A forma correta é **entrementes**, advérbio de **tempo** (= *"nesse meio-tempo / enquanto isso"*), e não conjunção adversativa.

> 🧠 **Mnemônico das 5 Coordenativas — A-A-A-C-E:** **A**ditiva · **A**dversativa · **A**lternativa · **C**onclusiva · **E**xplicativa.""",
        },
        {
            "id": "pt-sec-04",
            "order": 4,
            "title": "4. Conjunções Subordinativas Adverbiais (COMPLETO — 9 categorias)",
            "markdown": """Aqui estão **todas as 9 categorias** (as 4 do caderno + as 5 que faltavam para a prova).

| Categoria | Ideia | Principais conectivos | Pegadinha Cebraspe |
| --- | --- | --- | --- |
| **1. Causais** | Causa, motivo | *porque, já que, uma vez que, visto que, **porquanto**, **na medida em que**, **como** (início da frase)* | **Porquanto** = causa (≠ *conquanto*!). **Como** causal só vem no início (*"Como choveu, fiquei"*) |
| **2. Concessivas** | Oposição que **não impede** o fato principal | *embora, **conquanto**, ainda que, mesmo que, **posto que**, apesar de, a despeito de, **malgrado**, **em que pese (a)**, se bem que* | ⚠️ **Conquanto** e **posto que** são **concessivas** (= embora)! Trocar *porquanto* por *conquanto* = **ERRADO** |
| **3. Conformativas** | Conformidade, acordo | *conforme, de acordo com, como, segundo, **consoante (a)*** | *"Segundo o laudo..."* = conformativa |
| **4. Proporcionais** | Progressão simultânea | ***à medida que**, à proporção que, ao passo que, quanto mais... mais, enquanto* | ⚠️ Crase obrigatória em **à medida que** e **à proporção que** |
| **5. Condicionais** 🆕 | Condição, hipótese | *se, caso, **contanto que**, desde que, a menos que, salvo se, sem que* | ⚠️ **Contanto que** = condição (≠ *conquanto* = concessão!) |
| **6. Consecutivas** 🆕 | Consequência de intensidade | *tão / tanto / tamanho... **que**, de modo que, de sorte que, de forma que* | Causa vem antes, consequência vem depois do *que* |
| **7. Comparativas** 🆕 | Comparação | *como, mais/menos... (do) que, assim como, tal qual, que nem* | Verbo frequentemente elíptico (*"Ele corre mais que eu [corro]"*) |
| **8. Finais** 🆕 | Finalidade, objetivo | *para que, a fim de que, que (= para que), com o intuito de* | **A fim de** (separado) = finalidade · *Afim* (junto) = afinidade |
| **9. Temporais** 🆕 | Tempo | *quando, **enquanto**, assim que, logo que, mal, apenas, antes que, depois que, desde que (tempo)* | *"Mal chegou, começou a perícia"* (*mal* = logo que) |

> ⚠️ **Pegadinha nº 1 de Reescrita (`!>` do caderno):**
> - **à medida que** = **proporcional** (= *à proporção que*).
> - **na medida em que** = **causal** (= *porque, visto que*).
> - ❌ **"à medida em que"** e **"na medida que"** **NÃO EXISTEM** na norma culta!
> - Trocar *"à medida que"* por *"na medida em que"* **muda o sentido** (proporção → causa).

> ✏️ **Correção do caderno:**
> 1. No caderno saiu *"à medida em que"* — corrija para **à medida que** (sem *"em"*).
> 2. **Enquanto** apareceu em Causais e Proporcionais — em prova, **enquanto** é **temporal** ou **proporcional** (não causal!).

> 🧠 **Mnemônico das 3 irmãs traiçoeiras:** **POR**quanto = **POR**que (causa) · **CON**quanto = **CON**cessão (embora) · **CON**tanto que = **CON**dição (desde que).""",
        },
        {
            "id": "pt-sec-05",
            "order": 5,
            "title": "5. Transitividade Verbal e Partícula Apassivadora (`se`) (`i>`)",
            "markdown": """### Transitividade Verbal (como classificar em 5 segundos)

| Tipo | Precisa de complemento? | Preposição obrigatória? | Exemplo |
| --- | --- | --- | --- |
| **VI** (Intransitivo) | Não (sentido completo) | Não (pode ter adjunto adverbial) | *"O suspeito **morreu** / **chegou** cedo."* |
| **VTD** (Transitivo Direto) | Sim (**Objeto Direto**) | **Não** | *"O perito **analisou** o vestígio."* |
| **VTI** (Transitivo Indireto) | Sim (**Objeto Indireto**) | **Sim** | *"O caso **precisa de** perícia."* |
| **VTDI** (Bitransitivo) | Sim (OD + OI) | Em um dos objetos | *"O delegado **entregou** o laudo **ao juiz**."* |
| **VL** (De Ligação) | Liga sujeito a uma característica (predicativo) | — | *"A prova **estava** intacta."* (*ser, estar, parecer, ficar, permanecer, continuar, tornar-se*) |

### Partícula Apassivadora (PA) × Índice de Indeterminação do Sujeito (IIS)

| Critério | **PA** (Partícula Apassivadora) | **IIS** (Índice de Indeterminação) |
| --- | --- | --- |
| **Tipo de verbo** | **VTD** ou **VTDI** + *se* | **VTI**, **VI** ou **VL** + *se* |
| **Tem sujeito?** | **Sim** (sujeito paciente, sem preposição) | **Não** (sujeito indeterminado) |
| **Concordância** | Verbo **concorda** com o sujeito (sing. ou plural!) | Verbo **SEMPRE na 3ª pessoa do singular** |
| **Teste da voz passiva** | Aceita *"ser + particípio"* (*"Analisam-se vestígios"* = *"Vestígios são analisados"*) | **Não** aceita passiva analítica |
| **Exemplo certo** | *"Alugam-se casas"* · *"Analisaram-se os laudos"* | *"Precisa-se de peritos"* · *"Trata-se de crimes graves"* |

> ⚠️ **Pegadinha Cebraspe:** *"Trata-se de provas ilícitas"* → **VTI** (`tratar DE`) + *se* = **IIS** → verbo fica **obrigatoriamente no singular** (*"Tratam-se de..."* ❌). Já em *"Descartaram-se as provas ilícitas"* → **VTD** + *se* = **PA** → verbo vai ao **plural** concordando com *"as provas ilícitas"*!""",
        },
        {
            "id": "pt-sec-06",
            "order": 6,
            "title": "6. Concordância, Verbo Fazer Temporal, Denotativas e Causativos",
            "markdown": """### Concordância com Porcentagem (do caderno)

| Construção | Concordância correta | Regra |
| --- | --- | --- |
| Sem determinante antes do número | *"2% da população **votou**"* ✅ ou *"2% da população **votaram**"* ✅ | Concorda com o **especificador** (*população* = sing.) ou com o **número** (*2%* = plural) |
| Com determinante (artigo/pronome) antes | ***"Os** 2% da população **votaram**"* ✅ (*"votou"* ❌) | Quando há determinante antes do percentual, o verbo **concorda obrigatoriamente com o determinante** |

### Verbo FAZER em sentido temporal (impessoal)
- Indicando **tempo decorrido** ou **fenômeno da natureza**, o verbo **fazer** é **impessoal** (oração sem sujeito) → fica **SEMPRE na 3ª pessoa do singular**.
- Em locução verbal, transmite a impessoalidade ao auxiliar: *"**Deve fazer** três anos"* ✅ (*"Devem fazer"* ❌).

> ✏️ **Correção do caderno:** no caderno está *"sempre 2ª pessoa do singular"*. O certo é **3ª pessoa do singular** (*"Faz dois anos"*, *"Fazia muito calor"*).

### Palavras Denotativas (não pertencem a nenhuma das 10 classes tradicionais)

| Valor | Exemplos |
| --- | --- |
| **Inclusão** | *também, até, inclusive, mesmo* |
| **Retificação** | *aliás, isto é, ou melhor, digo* |
| **Exclusão** | *salvo, exceto, menos, senão, apenas, só* |
| **Designação** | *eis* (*"Eis o laudo."*) |
| **Realce / Expletiva** | *cá, lá, é que, só* (*"Eu é que sei"*) |

### Verbos Causativos (02/12): **deixar, mandar, fazer** + infinitivo
- Regra de ouro: quando o pronome funciona como sujeito do verbo no infinitivo após **deixar, mandar, fazer** (e sensitivos: *ver, ouvir, sentir*), usa-se **pronome oblíquo átono** (`me, te, o, a, nos, vos, os, as`), **NUNCA** pronome do caso reto (`eu, tu`).
  - ✅ *"Deixe-**me** abaixar o volume."* · *"Mandou-**o** sair."* · *"Fez-**me** revisar o laudo."*
  - ❌ *"Deixe **eu** abaixar o volume."* · *"Mandou **ele** sair."*""",
        },
        {
            "id": "pt-sec-07",
            "order": 7,
            "title": "7. Elipse, Zeugma (Vírgula Vicária), Assíndeto e Paralelismo",
            "markdown": """### Frase-modelo do caderno (02/12): *"Estudei inglês; Jorge, alemão."*

| Fenômeno | Onde aparece | O que é |
| --- | --- | --- |
| **Elipse** | *(Eu)* estudei inglês | Omissão de termo facilmente identificável pelo contexto/desinência |
| **Sujeito oculto** | *(Eu)* | Sinônimos em prova: **implícito**, **elíptico**, **desinencial** |
| **Assíndeto** | **`;`** (em vez de *"e"*) | Ligação de orações **sem conjunção** (oração coordenada assindética) |
| **Zeugma** | **`,`** após *Jorge* | Tipo específico de elipse em que se omite um termo **já citado antes** (*estudou*) |
| **Vírgula vicária** | *"Jorge**,** alemão"* | Nome técnico da vírgula que **marca a elipse/zeugma do verbo** |

> ⚠️ **Pegadinha Cebraspe:** *"A retirada da vírgula após 'Jorge' manteria a correção gramatical"* → **ERRADO**. A vírgula vicária é obrigatória para marcar a elipse do verbo *estudou*.

### Paralelismo: *"José morreu"* × *"José faleceu"*
- **Morfológico:** ambos são **verbos**.
- **Sintático:** ambos são **verbos intransitivos (VI)**.
- **Semântico:** **sim** — mantêm equivalência de sentido (sinônimos, mudando apenas o registro/formalidade).

> 🧠 **Dica de reescrita:** na Cebraspe, quando a banca troca uma expressão por outra em uma enumeração ou reescrita, cheque sempre os **3 planos**: **morfológico** (classe), **sintático** (regência/transitividade) e **semântico** (sentido).""",
        },
        {
            "id": "pt-sec-08",
            "order": 8,
            "title": "8. Correções do caderno (resumo rápido)",
            "markdown": """| # | Como estava no caderno | ✏️ Forma correta para a prova |
| --- | --- | --- |
| 1 | Verbo *fazer* temporal: *"sempre 2ª pessoa do singular"* | Sempre **3ª pessoa do singular** (*"Faz dois anos"*) |
| 2 | *"à medida em que"* × *"na medida em que"* | **à medida que** (proporcional, **sem "em"**) × **na medida em que** (causal) |
| 3 | *"Eminentemente = preste, totalmente, completamente"* | **Eminentemente** = **em alto grau / por excelência** (*prestes* = **iminente**) |
| 4 | *"Entremente"* listado nas adversativas | **Entrementes** é advérbio de **tempo** (*"enquanto isso"*), não adversativa |
| 5 | *"Enquanto"* listado em Causais e Proporcionais | Em regra, **enquanto** é **temporal** ou **proporcional**, não causal |
| 6 | *"Desapercebida = despercebida"* | Em prova rigorosa: **despercebido** = não notado; **desapercebido** = desprevenido |""",
        },
    ]

    memory_tables = [
        {
            "id": "pt-mt-coord",
            "order": 1,
            "title": "Conjunções Coordenativas (5 categorias)",
            "description": "Decore a sigla A-A-A-C-E e o 'pois' deslocado!",
            "headers": ["Conectivo / Exemplo", "Categoria", "Equivalente / Pegadinha"],
            "rows": [
                ["não só... mas também / bem como", "Aditiva", "Soma (e, nem)"],
                ["contudo / todavia / entretanto", "Adversativa", "Oposição (mas, porém)"],
                ["ora... ora / quer... quer", "Alternativa", "Alternância / escolha (ou)"],
                ["destarte / dessarte / por conseguinte", "Conclusiva", "Conclusão (logo, portanto)"],
                ["pois (posposto ao verbo, entre vírgulas)", "Conclusiva", "Equivale a 'portanto'"],
                ["pois (antes do verbo) / que (após imperativo)", "Explicativa", "Justificativa (porque)"],
            ],
        },
        {
            "id": "pt-mt-sub-1",
            "order": 2,
            "title": "Conjunções Subordinativas — Parte 1 (Caderno)",
            "description": "As 4 categorias mais cobradas em reescrita Cebraspe.",
            "headers": ["Conectivos", "Categoria", "Atenção na prova"],
            "rows": [
                ["porquanto / na medida em que / visto que", "Causal", "Indica motivo (porque, já que)"],
                ["conquanto / posto que / malgrado / em que pese", "Concessiva", "Indica oposição que não impede (embora)"],
                ["conforme / segundo / consoante (a)", "Conformativa", "Indica acordo / conformidade"],
                ["à medida que / à proporção que / ao passo que", "Proporcional", "Progressão simultânea (crase obrigatória)"],
            ],
        },
        {
            "id": "pt-mt-sub-2",
            "order": 3,
            "title": "Conjunções Subordinativas — Parte 2 (Complemento)",
            "description": "As 5 categorias que faltaram no caderno para fechar as 9 adverbiais.",
            "headers": ["Conectivos", "Categoria", "Exemplo / Diferenciação"],
            "rows": [
                ["contanto que / caso / desde que / salvo se", "Condicional", "Condição (≠ conquanto!)"],
                ["tão... que / de modo que / de sorte que", "Consecutiva", "Consequência de intensidade"],
                ["para que / a fim de que", "Final", "Objetivo / finalidade ('a fim' separado)"],
                ["mal / logo que / assim que / enquanto", "Temporal", "Tempo ('mal chegou' = logo que chegou)"],
                ["tal qual / assim como / mais... (do) que", "Comparativa", "Comparação (verbo frequentemente elíptico)"],
            ],
        },
        {
            "id": "pt-mt-pegadinhas",
            "order": 4,
            "title": "Conjunções 'Pegadinha' da Cebraspe",
            "description": "As trocas que mais derrubam candidatos em reescrita.",
            "headers": ["Conectivo", "Valor real", "NÃO confundir com"],
            "rows": [
                ["Conquanto", "Concessiva (= embora)", "Porquanto (causal) ou Contanto que (condicional)"],
                ["Porquanto", "Causal / Explicativa (= porque)", "Conquanto (concessiva)"],
                ["Posto que", "Concessiva (= embora)", "Causal (já que)"],
                ["Contanto que", "Condicional (= desde que)", "Conquanto (concessiva)"],
                ["À medida que", "Proporcional (= à proporção que)", "Na medida em que (causal)"],
                ["Na medida em que", "Causal (= visto que, porque)", "À medida que (proporcional)"],
                ["Destarte / Dessarte", "Conclusiva (= portanto, assim)", "Adversativa"],
            ],
        },
        {
            "id": "pt-mt-paronimos",
            "order": 5,
            "title": "Parônimos e Vocabulário do Caderno",
            "description": "Teste direto os pares e palavras que a professora passou.",
            "headers": ["Palavra", "Significado correto"],
            "rows": [
                ["Retificar", "Corrigir, consertar"],
                ["Ratificar", "Confirmar, validar"],
                ["Eminente", "Célebre, ilustre, elevado"],
                ["Iminente", "Prestes a acontecer"],
                ["Eminentemente", "Em alto grau, por excelência"],
                ["Incipiente", "Iniciante, principiante (C de começo)"],
                ["Insipiente", "Sem sabedoria, ignorante (S de sem saber)"],
                ["Defeso", "Proibido, vedado"],
                ["Sucedâneo", "Substituto"],
                ["Escorreita", "Correta, sem erros"],
                ["Imperioso", "Urgente, indispensável, obrigatório"],
                ["Multívoca", "Polissêmica (vários sentidos)"],
            ],
        },
        {
            "id": "pt-mt-dificeis",
            "order": 6,
            "title": "Palavras 'Difíceis' Frequentes na Cebraspe",
            "description": "Lista i> das palavras que mais caem em substituição vocabular.",
            "headers": ["Palavra", "Sinônimo de prova"],
            "rows": [
                ["Precípuo", "Principal, essencial"],
                ["Prescindir (de)", "Dispensar, abrir mão"],
                ["Corroborar", "Confirmar, reforçar"],
                ["Mitigar", "Amenizar, atenuar"],
                ["Obstar", "Impedir, dificultar"],
                ["Ensejar", "Possibilitar, ocasionar"],
                ["Inexorável", "Inevitável, implacável"],
                ["Inócuo", "Sem efeito, inofensivo"],
                ["Anuir", "Concordar, consentir"],
                ["Peremptório", "Definitivo, categórico"],
            ],
        },
        {
            "id": "pt-mt-se-sintaxe",
            "order": 7,
            "title": "Partícula SE (PA × IIS), PROSA × CISSO e Verbos Especiais",
            "description": "Resumo de ataque rápido para sintaxe da Cebraspe.",
            "headers": ["Estrutura", "Classificação / Regra", "Exemplo correto"],
            "rows": [
                ["VTD / VTDI + se", "Partícula Apassivadora (concorda com sujeito)", "Analisaram-se os vestígios"],
                ["VTI / VI / VL + se", "Índice de Indeterminação (sempre 3ª sing.)", "Precisa-se de peritos / Trata-se de laudos"],
                ["PROSA (que = o qual)", "Pronome Relativo → Oração Sub. Adjetiva", "O laudo que (= o qual) li"],
                ["CISSO (oração = ISSO)", "Conjunção Integrante → Oração Sub. Substantiva", "Quero que venha (= Quero ISSO)"],
                ["Fazer (tempo decorrido)", "Impessoal → SEMPRE 3ª pessoa do singular", "Faz dois anos / Deve fazer meses"],
                ["Deixar / Mandar / Fazer + inf.", "Verbo causativo → pronome oblíquo átono", "Deixe-me abaixar o volume"],
            ],
        },
    ]

    drills = [
        {
            "id": "pt-drill-dia-01",
            "day": 1,
            "date": "05/12/2026",
            "title": "Dia 1 · Conjunções e Vocabulário",
            "intro": "Primeiro treino de memorização de Português focado no caderno completo (30/11 a 02/12): conjunções pegadinha, palavras difíceis e regras de sintaxe.",
            "isCurrent": True,
            "focusItems": [
                {
                    "rule": "🧠 PORquanto = PORque (causa) · CONquanto = CONcessão (embora) · CONtanto que = CONdição (desde que)",
                    "example": "Trocar 'porquanto' por 'conquanto' SEMPRE altera o sentido",
                },
                {
                    "rule": "⚠️ 'À medida que' = proporcional (sem 'em') · 'Na medida em que' = causal",
                    "example": "'À medida em que' NÃO existe na norma culta",
                },
                {
                    "rule": "🧠 PA (VTD + se) concorda com o sujeito · IIS (VTI/VI/VL + se) sempre no singular",
                    "example": "'Analisaram-se os vestígios' (PA) × 'Precisa-se de peritos' (IIS)",
                },
                {
                    "rule": "✏️ Verbo FAZER temporal = sempre 3ª pessoa do singular · Causativos (deixar/mandar/fazer) = pronome oblíquo átono",
                    "example": "'Faz dois anos' · 'Deixe-me abaixar o volume'",
                },
            ],
            "tableExercises": [
                {
                    "id": "pt-d1-t1",
                    "title": "1. Classifique a conjunção",
                    "headers": ["Conectivo", "Categoria"],
                    "rows": [
                        ["Conquanto", "Concessiva"],
                        ["Porquanto", "Causal"],
                        ["Posto que", "Concessiva"],
                        ["Destarte", "Conclusiva"],
                        ["À medida que", "Proporcional"],
                        ["Na medida em que", "Causal"],
                        ["Consoante", "Conformativa"],
                        ["Contanto que", "Condicional"],
                    ],
                },
                {
                    "id": "pt-d1-t2",
                    "title": "2. Vocabulário e parônimos do caderno",
                    "headers": ["Palavra", "Significado"],
                    "rows": [
                        ["Defeso", "Proibido"],
                        ["Sucedâneo", "Substituto"],
                        ["Escorreita", "Correta"],
                        ["Imperioso", "Urgente / indispensável"],
                        ["Retificar", "Corrigir"],
                        ["Ratificar", "Confirmar"],
                        ["Incipiente", "Iniciante"],
                        ["Insipiente", "Sem sabedoria / ignorante"],
                    ],
                },
            ],
            "vfBlocks": [
                {
                    "id": "pt-d1-vf3",
                    "secNum": "3",
                    "title": "3. Verdadeiro ou Falso (Sintaxe, Reescrita e Correções do Caderno)",
                    "items": [
                        {
                            "key": "3.1",
                            "statement": "Em 'Os 2% da população votou', a concordância verbal no singular está correta por concordar com 'população'.",
                            "isTrue": False,
                            "explanation": "Falsa: quando há artigo plural antes do percentual ('Os 2%'), o verbo vai obrigatoriamente para o plural ('votaram'). Sem artigo ('2% da população'), ambos valem.",
                        },
                        {
                            "key": "3.2",
                            "statement": "O verbo 'fazer', indicando tempo decorrido, é impessoal e deve ficar sempre na 3ª pessoa do singular.",
                            "isTrue": True,
                            "explanation": "Verdadeira: ex. 'Faz dois anos' / 'Deve fazer três meses'.",
                        },
                        {
                            "key": "3.3",
                            "statement": "Na frase 'Deixe eu abaixar o volume', o uso do pronome 'eu' após o verbo causativo 'deixar' atende à norma culta.",
                            "isTrue": False,
                            "explanation": "Falsa: com verbos causativos (deixar, mandar, fazer) + infinitivo, usa-se pronome oblíquo átono ('Deixe-me abaixar o volume').",
                        },
                        {
                            "key": "3.4",
                            "statement": "Em 'Estudei inglês; Jorge, alemão', a vírgula após 'Jorge' é chamada de vírgula vicária e marca um zeugma.",
                            "isTrue": True,
                            "explanation": "Verdadeira: omite o verbo 'estudou', já mencionado antes (zeugma).",
                        },
                        {
                            "key": "3.5",
                            "statement": "A locução 'à medida em que' é sinônima culta de 'à proporção que'.",
                            "isTrue": False,
                            "explanation": "Falsa: 'à medida em que' é erro gramatical (híbrido inexistente). O correto é 'à medida que' (proporcional) ou 'na medida em que' (causal).",
                        },
                        {
                            "key": "3.6",
                            "statement": "Em 'Trata-se de vestígios antigos', o 'se' é índice de indeterminação do sujeito e o verbo não pode ir para o plural.",
                            "isTrue": True,
                            "explanation": "Verdadeira: 'tratar de' é VTI + se = IIS → verbo obrigatoriamente na 3ª pessoa do singular.",
                        },
                        {
                            "key": "3.7",
                            "statement": "Em 'Quero que venha', o termo 'que' é pronome relativo e inicia uma oração subordinada adjetiva.",
                            "isTrue": False,
                            "explanation": "Falsa: aplica-se o teste do CISSO ('Quero ISSO') → conjunção integrante + oração subordinada substantiva.",
                        },
                        {
                            "key": "3.8",
                            "statement": "O advérbio 'eminentemente' significa 'prestes a acontecer'.",
                            "isTrue": False,
                            "explanation": "Falsa: 'eminentemente' significa 'em alto grau / por excelência'. Quem significa 'prestes a acontecer' é 'iminente'.",
                        },
                        {
                            "key": "3.9",
                            "statement": "Substituir 'porquanto' por 'conquanto' em uma frase mantém o sentido original, pois ambos são conectivos causais.",
                            "isTrue": False,
                            "explanation": "Falsa: 'porquanto' é causal/explicativa; 'conquanto' é concessiva (= embora).",
                        },
                        {
                            "key": "3.10",
                            "statement": "O vocábulo 'prescindir' significa 'dispensar, abrir mão', enquanto 'imprescindível' significa 'indispensável'.",
                            "isTrue": True,
                            "explanation": "Verdadeira: pegadinha clássica da Cebraspe!",
                        },
                    ],
                }
            ],
            "checklist": [
                "Separo conquanto (concessão), porquanto (causa) e contanto que (condição)",
                "Separo à medida que (proporção) e na medida em que (causa) e nunca uso 'à medida em que'",
                "Sei identificar PA (VTD + se → concorda) × IIS (VTI/VI/VL + se → singular)",
                "Sei que FAZER temporal é 3ª pessoa do singular e causativos pedem pronome oblíquo átono",
                "Separo os parônimos eminente/iminente, retificar/ratificar, incipiente/insipiente",
            ],
            "gabarito": {},
        },
        {
            "id": "pt-drill-dia-02",
            "day": 2,
            "date": "06/12/2026",
            "title": "Dia 2 · Palavras Difíceis e Conjunções Completas",
            "intro": "Treino focado nas 5 categorias novas de conjunções + lista i> de palavras difíceis que a Cebraspe cobra em provas policiais.",
            "isCurrent": False,
            "focusItems": [
                {
                    "rule": "🧠 'Pois' ANTES do verbo = explicativa · 'Pois' APÓS o verbo (entre vírgulas) = conclusiva (= portanto)",
                    "example": "'Chegou atrasado; perdeu, pois, a audiência.'",
                },
                {
                    "rule": "⚠️ 'Malgrado' e 'em que pese (a)' são CONCESSIVAS (= apesar de / embora)",
                    "example": "'Malgrado a chuva, a perícia foi concluída.'",
                },
                {
                    "rule": "🧠 'Corroborar' = confirmar/reforçar · 'Mitigar' = amenizar · 'Obstar' = impedir · 'Inócuo' = sem efeito",
                    "example": "'O laudo corroborou o depoimento da testemunha.'",
                },
            ],
            "tableExercises": [
                {
                    "id": "pt-d2-t1",
                    "title": "1. Palavras difíceis da Cebraspe",
                    "headers": ["Palavra", "Sinônimo de prova"],
                    "rows": [
                        ["Precípuo", "Principal / essencial"],
                        ["Prescindir", "Dispensar / abrir mão"],
                        ["Corroborar", "Confirmar / reforçar"],
                        ["Mitigar", "Amenizar / atenuar"],
                        ["Obstar", "Impedir / dificultar"],
                        ["Inócuo", "Sem efeito / inofensivo"],
                        ["Anuir", "Concordar / consentir"],
                        ["Peremptório", "Definitivo / categórico"],
                    ],
                },
                {
                    "id": "pt-d2-t2",
                    "title": "2. Conjunções (todas as categorias)",
                    "headers": ["Conectivo", "Categoria"],
                    "rows": [
                        ["Malgrado", "Concessiva"],
                        ["Pois (após o verbo)", "Conclusiva"],
                        ["A fim de que", "Final"],
                        ["Mal (= logo que)", "Temporal"],
                        ["Tão... que", "Consecutiva"],
                        ["Ora... ora", "Alternativa"],
                        ["Salvo se", "Condicional"],
                        ["Não obstante", "Adversativa / Concessiva"],
                    ],
                },
            ],
            "vfBlocks": [
                {
                    "id": "pt-d2-vf3",
                    "secNum": "3",
                    "title": "3. Verdadeiro ou Falso (Pegadinhas de prova)",
                    "items": [
                        {
                            "key": "3.1",
                            "statement": "Em 'O delegado, pois, determinou a perícia', a conjunção 'pois' tem valor conclusivo e equivale a 'portanto'.",
                            "isTrue": True,
                            "explanation": "Verdadeira: posposta ao verbo (ou deslocada entre vírgulas), 'pois' é conclusiva.",
                        },
                        {
                            "key": "3.2",
                            "statement": "O advérbio 'entrementes' é sinônimo de 'todavia' e introduz oração coordenada adversativa.",
                            "isTrue": False,
                            "explanation": "Falsa: 'entrementes' significa 'nesse meio-tempo / enquanto isso' (valor temporal).",
                        },
                        {
                            "key": "3.3",
                            "statement": "Em 'Analisam-se vestígios digitais no laboratório', o verbo está no plural porque 'vestígios digitais' é o sujeito paciente.",
                            "isTrue": True,
                            "explanation": "Verdadeira: 'analisar' é VTD + se = PA → voz passiva sintética ('Vestígios digitais são analisados').",
                        },
                        {
                            "key": "3.4",
                            "statement": "As palavras 'percentual' e 'porcentual' são parônimas com significados distintos.",
                            "isTrue": False,
                            "explanation": "Falsa: são formas variantes (ambas corretas, com o mesmo significado).",
                        },
                        {
                            "key": "3.5",
                            "statement": "Uma palavra 'multívoca' é aquela que possui vários significados, sendo sinônima de 'polissêmica'.",
                            "isTrue": True,
                            "explanation": "Verdadeira: conceito direto do caderno (02/12).",
                        },
                        {
                            "key": "3.6",
                            "statement": "Em 'Como chovia forte, a equipe adiou a diligência', a conjunção 'como' tem valor conformativo.",
                            "isTrue": False,
                            "explanation": "Falsa: no início da frase indicando motivo (= já que / visto que), 'como' tem valor CAUSAL.",
                        },
                    ],
                }
            ],
            "checklist": [
                "Acerto o significado das 10 palavras difíceis da Cebraspe sem hesitar",
                "Reconheço 'pois' conclusivo (posposto) e 'como' causal (início da frase)",
                "Diferencio formas variantes (mesmo sentido) de parônimos (sentidos diferentes)",
            ],
            "gabarito": {},
        },
    ]

    # 30 Questões (Dia 1, Dia 2 e Dia 3 — 10 por dia, misturadas!)
    # Mantém as 8 reais verificadas Cebraspe (PRF 2013, TCDF 2023, IRBr 2008) + 22 autorais nível Perito!
    questions = [
        # ================= DIA 1 (10 questões) =================
        {
            "id": "pt-a1",
            "code": "A1",
            "day": 1,
            "topicCode": "A",
            "type": "ce",
            "prompt": 'Trecho: "...e não por deficiência da ciência (é ciência demais), que se supera a si mesma a cada dia...". Tendo a oração "que se supera a si mesma a cada dia" caráter explicativo, o vocábulo "que" poderia ser corretamente substituído por **pois** ou **porque**, sem prejuízo do sentido original do período.',
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": '"que" é pronome relativo (PROSA: retoma "a ciência"). Trocar por "pois/porque" cria relação de causa/explicação que não existia e altera o sentido.',
            "board": "Cebraspe",
            "organ": "PRF",
            "role": "Policial Rodoviário Federal",
            "year": 2013,
            "confidence": "Blog",
            "examUrl": "https://www.lsensino.com.br/wp-content/uploads/2018/10/PRF-2013-PROVA-1-DE-10-1.pdf",
            "lawWarning": "",
        },
        {
            "id": "pt-a2",
            "code": "A2",
            "day": 1,
            "topicCode": "A",
            "type": "ce",
            "prompt": "Texto: *O laudo pericial não foi concluído no prazo inicial, porquanto o laboratório aguardava o reagente importado.* Mantêm-se a correção gramatical e o sentido original do período caso o vocábulo **porquanto** seja substituído por **conquanto**.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "Pegadinha clássica: 'porquanto' é causal (= porque/já que); 'conquanto' é concessiva (= embora). A troca inverte a lógica do texto.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-b1",
            "code": "B1",
            "day": 1,
            "topicCode": "B",
            "type": "ce",
            "prompt": "Texto: *É defeso ao perito criminal divulgar vestígios do inquérito antes da juntada do laudo oficial, sendo imperioso preservar o sigilo da investigação.* Os termos **defeso** e **imperioso** poderiam ser substituídos, respectivamente, por **proibido** e **indispensável**, sem prejuízo do sentido original.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto: defeso = proibido/vedado; imperioso = urgente/indispensável/obrigatório; e 'respectivamente' respeita a ordem citada.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-c1",
            "code": "C1",
            "day": 1,
            "topicCode": "C",
            "type": "ce",
            "prompt": 'Trecho: "...identificar os fatores que influenciam esse crescimento." A inserção de uma vírgula logo após "fatores" prejudicaria o sentido do texto, pois a oração que se segue é necessariamente restritiva. *(enunciado resumido)*',
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": '"fatores" é genérico e precisa ser restringido; inserir vírgula transformaria a oração restritiva em explicativa, alterando o sentido (justificativa oficial Cebraspe).',
            "board": "Cebraspe",
            "organ": "TCDF",
            "role": "Conhecimentos Básicos",
            "year": 2023,
            "confidence": "Oficial",
            "examUrl": "https://cdn.cebraspe.org.br/concursos/tc_df_23/arquivos/897_TCDF_CB1_01_COM_JUSTIFICATIVA.PDF",
            "lawWarning": "",
        },
        {
            "id": "pt-d1",
            "code": "D1",
            "day": 1,
            "topicCode": "D",
            "type": "ce",
            "prompt": "Texto: *Na delegacia especializada, analisaram-se minuciosamente todos os vestígios coletados no local do crime.* No período, o pronome **se** classifica-se como índice de indeterminação do sujeito, razão pela qual o verbo poderia ser flexionado no singular (**analisou-se**) sem prejuízo da correção gramatical.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "'Analisar' é VTD + se = Partícula Apassivadora (PA). 'Todos os vestígios coletados' é sujeito paciente no plural, obrigando o verbo no plural ('Foram analisados').",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-a3",
            "code": "A3",
            "day": 1,
            "topicCode": "A",
            "type": "ce",
            "prompt": "Texto: *À medida que os exames toxicológicos avançavam, novas hipóteses investigativas eram descartadas pela equipe.* A substituição de **À medida que** por **Na medida em que** manteria a correção gramatical e o sentido original do período.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "'À medida que' = proporcional (simultaneidade); 'na medida em que' = causal (motivo). A troca muda o sentido lógico do texto!",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-b2",
            "code": "B2",
            "day": 1,
            "topicCode": "B",
            "type": "ce",
            "prompt": "Texto: *O diretor do instituto assinou o despacho para retificar o laudo anterior, confirmando todas as conclusões já apresentadas pelo perito.* O vocábulo **retificar** está empregado de forma semanticamente adequada ao contexto de confirmação descrito no período.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "Parônimos! Confirmar = **ratificar**. **Retificar** significa corrigir/alterar erro — contradiz 'confirmando todas as conclusões'.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-e1",
            "code": "E1",
            "day": 1,
            "topicCode": "E",
            "type": "ce",
            "prompt": "Texto: *A equipe da capital analisou os vestígios biológicos; a do interior, as amostras químicas.* A vírgula empregada imediatamente após o vocábulo **interior** justifica-se por marcar a elipse (zeugma) da forma verbal **analisou**, sendo sua supressão gramaticalmente incorreta.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto: é a vírgula vicária marcando o zeugma do verbo 'analisou' já citado na primeira oração.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-d2",
            "code": "D2",
            "day": 1,
            "topicCode": "D",
            "type": "ce",
            "prompt": 'Trecho: "Pesquisas recentes nessa área têm enfatizado...". A substituição de "têm enfatizado" por **veem enfatizando** manteria o sentido e a correção do texto. *(enunciado resumido)*',
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": '"têm enfatizado" equivaleria a **vêm** enfatizando (verbo vir, 3ª p. plural); "veem" é do verbo ver (justificativa oficial Cebraspe).',
            "board": "Cebraspe",
            "organ": "TCDF",
            "role": "Conhecimentos Básicos",
            "year": 2023,
            "confidence": "Oficial",
            "examUrl": "https://cdn.cebraspe.org.br/concursos/tc_df_23/arquivos/897_TCDF_CB1_01_COM_JUSTIFICATIVA.PDF",
            "lawWarning": "",
        },
        {
            "id": "pt-c2",
            "code": "C2",
            "day": 1,
            "topicCode": "C",
            "type": "ce",
            "prompt": 'Trecho: "Na realidade, entre o que consideramos bem e o que consideramos mal...". No trecho "o que consideramos bem", o vocábulo "que" classifica-se como pronome e exerce a função de complemento da forma verbal "consideramos".',
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": '"o que" = aquilo que; o pronome relativo "que" funciona como objeto direto (complemento) de "consideramos" (consideramos aquilo bem).',
            "board": "Cebraspe",
            "organ": "PRF",
            "role": "Policial Rodoviário Federal",
            "year": 2013,
            "confidence": "Blog",
            "examUrl": "https://www.lsensino.com.br/wp-content/uploads/2018/10/PRF-2013-PROVA-1-DE-10-1.pdf",
            "lawWarning": "",
        },

        # ================= DIA 2 (10 questões) =================
        {
            "id": "pt-a4",
            "code": "A4",
            "day": 2,
            "topicCode": "A",
            "type": "ce",
            "prompt": "Texto: *Posto que as condições climáticas fossem adversas, os peritos preservaram integralmente o local do crime.* Sem prejuízo da correção gramatical e do sentido original, a locução **Posto que** pode ser substituída por **Embora** ou **Conquanto**.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto: 'posto que', 'embora' e 'conquanto' são todas conjunções subordinativas concessivas e regem o verbo no subjuntivo ('fossem').",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-b3",
            "code": "B3",
            "day": 2,
            "topicCode": "B",
            "type": "mc",
            "prompt": "Texto: *O ______ criminalista alertou para o risco ______ de contaminação dos vestígios, pois a equipe ainda era ______ naquele procedimento específico.* Assinale a opção que preenche, correta e respectivamente, as lacunas do período.",
            "options": [
                {"key": "A", "text": "iminente — eminente — insipiente"},
                {"key": "B", "text": "eminente — iminente — incipiente"},
                {"key": "C", "text": "eminente — iminente — insipiente"},
                {"key": "D", "text": "iminente — eminente — incipiente"},
                {"key": "E", "text": "eminentemente — iminente — incipiente"},
            ],
            "answer": "B",
            "explanation": "Eminente = ilustre/notável; iminente = prestes a acontecer; incipiente = iniciante/principiante (com C de começo). ('Insipiente' seria ignorante/sem sabedoria; aqui trata-se de equipe iniciante no procedimento.)",
            "board": "Autoral",
            "organ": "Estilo FGV / Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-d3",
            "code": "D3",
            "day": 2,
            "topicCode": "D",
            "type": "ce",
            "prompt": "Texto: *Deve fazer cinco anos que o instituto adotou o novo protocolo de cadeia de custódia.* A substituição de **Deve fazer** por **Devem fazer** manteria a correção gramatical, visto que o verbo concordaria com **cinco anos**.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "Verbo 'fazer' indicando tempo decorrido é impessoal (3ª pessoa do singular) e transmite a impessoalidade ao verbo auxiliar: só 'Deve fazer' está correto.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-c3",
            "code": "C3",
            "day": 2,
            "topicCode": "C",
            "type": "ce",
            "prompt": 'Trecho: "Mas a opção entre o certo e o errado não se coloca apenas na esfera de temas polêmicos que atraem os holofotes da mídia." Infere-se desse período que nem todos "os temas polêmicos" recebem a atenção dos meios de comunicação.',
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Sem vírgula, 'que atraem os holofotes da mídia' é oração adjetiva restritiva: delimita apenas parte dos temas polêmicos, logo nem todos recebem atenção.",
            "board": "Cebraspe",
            "organ": "PRF",
            "role": "Policial Rodoviário Federal",
            "year": 2013,
            "confidence": "Blog",
            "examUrl": "https://www.lsensino.com.br/wp-content/uploads/2018/10/PRF-2013-PROVA-1-DE-10-1.pdf",
            "lawWarning": "",
        },
        {
            "id": "pt-a5",
            "code": "A5",
            "day": 2,
            "topicCode": "A",
            "type": "ce",
            "prompt": "Texto: *O exame de DNA corroborou a hipótese inicial; o inquérito seguiu, pois, para o indiciamento do suspeito.* A substituição de **pois** por **destarte** ou **portanto**, com os devidos ajustes de pontuação, preservaria o sentido conclusivo original.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto: 'pois' posposto ao verbo (entre vírgulas) tem valor conclusivo, equivalente a 'portanto', 'logo', 'destarte' e 'dessarte'.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-d4",
            "code": "D4",
            "day": 2,
            "topicCode": "D",
            "type": "ce",
            "prompt": "Texto: *Os 3% da população que presenciaram o acidente colaboraram com a perícia.* A forma verbal **colaboraram** poderia ser flexionada no singular (**colaborou**), em concordância com o substantivo **população**, sem prejuízo da correção gramatical.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "Com o artigo no plural antecedendo o percentual (**Os** 3%), a concordância no plural (**colaboraram**) é obrigatória! Só seria facultativa sem o artigo ('3% da população colaborou/colaboraram').",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-b4",
            "code": "B4",
            "day": 2,
            "topicCode": "B",
            "type": "ce",
            "prompt": "Texto: *O papel precípuo da perícia oficial não pode prescindir de rigor metodológico.* Mantém-se o sentido original ao reescrever o trecho como: *O papel principal da perícia oficial não pode dispensar rigor metodológico.*",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto! 'Precípuo' = principal/essencial; 'prescindir de' = dispensar/abrir mão de.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-c4",
            "code": "C4",
            "day": 2,
            "topicCode": "C",
            "type": "ce",
            "prompt": 'A substituição de "cujo" por **o qual** mantém a correção gramatical do período. *(Questão clássica sobre a regra de emprego do pronome relativo "cujo".)*',
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": '"cujo" indica posse (ex.: o carro do policial) e concorda com o termo possuído; "o qual" não expressa posse e não substitui "cujo".',
            "board": "Cespe",
            "organ": "Instituto Rio Branco",
            "role": "Diplomata",
            "year": 2008,
            "confidence": "Blog",
            "examUrl": "https://www.qconcursos.com/questoes-de-concursos/questoes/31e267e9-76",
            "lawWarning": "",
        },
        {
            "id": "pt-d5",
            "code": "D5",
            "day": 2,
            "topicCode": "D",
            "type": "ce",
            "prompt": "Texto: *O coordenador deixou o estagiário fotografar o vestígio e mandou-o preencher a ficha de custódia.* Caso a expressão **o estagiário** seja substituída por pronome pessoal, a forma correta segundo a norma culta é **deixou ele fotografar**, pois o pronome atua como sujeito do infinitivo.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "Com verbos causativos (deixar, mandar, fazer) + infinitivo, a norma culta exige pronome oblíquo átono (**deixou-o fotografar**), e nunca caso reto ('deixou ele').",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-e2",
            "code": "E2",
            "day": 2,
            "topicCode": "E",
            "type": "ce",
            "prompt": "Texto: *Todos os agentes compareceram à audiência, salvo o perito de plantão; eis o relatório assinado.* Os vocábulos **salvo** e **eis** funcionam no período como palavras denotativas de exclusão e de designação, respectivamente.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto! Palavras denotativas do caderno: salvo/exceto/menos = exclusão; eis = designação.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },

        # ================= DIA 3 (10 questões) =================
        {
            "id": "pt-a6",
            "code": "A6",
            "day": 3,
            "topicCode": "A",
            "type": "ce",
            "prompt": "Texto: *Malgrado a escassez de vestígios no local, o laudo balístico elucidou a dinâmica do disparo.* A substituição de **Malgrado** por **A despeito de** ou **Em que pese** manteria o sentido concessivo original.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto: 'malgrado', 'a despeito de' e 'em que pese' são expressões de valor concessivo (= apesar de).",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-a7",
            "code": "A7",
            "day": 3,
            "topicCode": "A",
            "type": "ce",
            "prompt": "Texto: *O laboratório liberará o resultado hoje, contanto que o sistema de conferência seja restabelecido.* A locução **contanto que** expressa ideia de concessão, podendo ser substituída por **conquanto** sem alteração de sentido.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "'Contanto que' é **condicional** (= desde que / caso); 'conquanto' é **concessiva** (= embora). Troca clássica de banca!",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-c5",
            "code": "C5",
            "day": 3,
            "topicCode": "C",
            "type": "ce",
            "prompt": "Texto: *O delegado verificou que o lacre estava rompido, mas o envelope que continha o projétil permaneceu intacto.* As duas ocorrências do vocábulo **que** exercem a mesma função morfológica de pronome relativo.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "1º 'que' = CISSO ('O delegado verificou ISSO' → Conjunção Integrante, oração substantiva). 2º 'que' = PROSA ('o envelope O QUAL continha...' → Pronome Relativo, oração adjetiva).",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-b5",
            "code": "B5",
            "day": 3,
            "topicCode": "B",
            "type": "ce",
            "prompt": "Texto: *A medida adotada revelou-se inócua para mitigar os atrasos, mas o novo protocolo ensejou ganhos expressivos.* Os termos **inócua**, **mitigar** e **ensejou** significam, respectivamente, **sem efeito**, **amenizar** e **possibilitou**.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto! Três palavras frequentes da Cebraspe na ordem exata ('respectivamente').",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-d6",
            "code": "D6",
            "day": 3,
            "topicCode": "D",
            "type": "ce",
            "prompt": "Texto: *Trata-se de exames complexos e precisa-se de equipamentos calibrados para a conclusão do laudo.* Ambas as formas verbais estão corretamente empregadas na 3ª pessoa do singular porque o pronome **se**, nos dois casos, atua como índice de indeterminação do sujeito.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "Correto! 'Tratar de' e 'precisar de' são VTI (exigem preposição 'de') + se = IIS → verbos obrigatoriamente na 3ª pessoa do singular.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-a8",
            "code": "A8",
            "day": 3,
            "topicCode": "A",
            "type": "ce",
            "prompt": 'Trecho: "...esses comportamentos são publicamente condenados na maior parte do mundo." Sem prejuízo para o sentido original, o trecho poderia ser reescrito assim: *publicamente, esses comportamentos consideram-se condenados em quase todo o mundo.*',
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": '"ser condenado" ≠ "considerar-se condenado"; a reescrita muda o sentido original (questão clássica de reescrita Cebraspe).',
            "board": "Cebraspe",
            "organ": "PRF",
            "role": "Policial Rodoviário Federal",
            "year": 2013,
            "confidence": "Blog",
            "examUrl": "https://www.lsensino.com.br/wp-content/uploads/2018/10/PRF-2013-PROVA-1-DE-10-1.pdf",
            "lawWarning": "",
        },
        {
            "id": "pt-b6",
            "code": "B6",
            "day": 3,
            "topicCode": "B",
            "type": "ce",
            "prompt": "Texto: *Nenhuma cópia informal serve de sucedâneo do documento oficial; a redação deve ser escorreita e evitar termos multívocos.* O vocábulo **sucedâneo** equivale a **consequência**, e **multívocos** equivale a **polissêmicos**.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "'Multívoco' = polissêmico (certo), MAS **sucedâneo** significa **substituto**, e não 'consequência'! Metade certa + metade errada = ERRADO na Cebraspe.",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-a9",
            "code": "A9",
            "day": 3,
            "topicCode": "A",
            "type": "mc",
            "prompt": "Texto: *Como o perito identificou vestígios latentes no vidro, solicitou a coleta imediata, consoante prevê o art. 158-B do CPP.* As conjunções **Como** e **consoante** estabelecem, respectivamente, relações de:",
            "options": [
                {"key": "A", "text": "comparação e concessão"},
                {"key": "B", "text": "causa e conformidade"},
                {"key": "C", "text": "conformidade e causa"},
                {"key": "D", "text": "condição e consequência"},
                {"key": "E", "text": "proporção e finalidade"},
            ],
            "answer": "B",
            "explanation": "'Como' no início do período indicando motivo (= visto que / já que) é **causal**; 'consoante' (= conforme / segundo) é **conformativa**.",
            "board": "Autoral",
            "organ": "Estilo FGV / Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "pt-d7",
            "code": "D7",
            "day": 3,
            "topicCode": "D",
            "type": "ce",
            "prompt": 'Trecho: "Os cientistas afirmam que podem realmente construir agora a bomba limpa." A forma verbal "podem" está empregada no sentido de **têm autorização**.',
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": 'No contexto de "podem construir", o verbo poder indica **capacidade / possibilidade técnica**, e não permissão ou autorização.',
            "board": "Cebraspe",
            "organ": "PRF",
            "role": "Policial Rodoviário Federal",
            "year": 2013,
            "confidence": "Blog",
            "examUrl": "https://www.lsensino.com.br/wp-content/uploads/2018/10/PRF-2013-PROVA-1-DE-10-1.pdf",
            "lawWarning": "",
        },
        {
            "id": "pt-e3",
            "code": "E3",
            "day": 3,
            "topicCode": "E",
            "type": "ce",
            "prompt": "Texto: *O perito examinou o local, fotografou os vestígios e redigiu o laudo; entrementes, a equipe de investigação ouvia as testemunhas.* O vocábulo **entrementes** introduz ideia de oposição e pode ser substituído por **todavia** sem alteração de sentido.",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "Correção do caderno aplicada! 'Entrementes' é advérbio de **tempo** (= enquanto isso / nesse meio-tempo), não adversativa (= todavia).",
            "board": "Autoral",
            "organ": "Estilo Cebraspe",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
    ]

    return {
        "id": "portugues",
        "slug": "portugues",
        "name": "Português e Interpretação de Texto",
        "shortName": "Português",
        "icon": "BookOpen",
        "color": "sky",
        "order": 2,
        "envios": envios,
        "topicCodes": topic_codes,
        "summarySections": summary_sections,
        "questions": questions,
        "drills": drills,
        "memoryTables": memory_tables,
    }


def main():
    data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    new_pt = build_portugues_subject()
    data["generatedAt"] = "2026-12-05T12:35:00-03:00"
    data["subjects"] = [
        new_pt if s["id"] == "portugues" else s for s in data["subjects"]
    ]
    SEED_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Português atualizado: {len(new_pt['summarySections'])} seções, "
        f"{len(new_pt['questions'])} questões, {len(new_pt['drills'])} treinos, "
        f"{len(new_pt['memoryTables'])} tabelas flash."
    )


if __name__ == "__main__":
    main()

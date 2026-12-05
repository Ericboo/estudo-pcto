#!/usr/bin/env python3
"""
Converte os 5 arquivos Markdown exportados do Claude (docs/claude-exports/)
em src/data/seedData.json para popular o Firestore (e o modo offline/preview).
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORTS = ROOT / "docs" / "claude-exports"
OUT = ROOT / "src" / "data" / "seedData.json"


def parse_summary(filepath: Path):
    text = filepath.read_text(encoding="utf-8")
    lines = text.splitlines()

    envios = []
    sections = []
    current_title = None
    current_lines = []
    order = 0

    for line in lines:
        if line.startswith("## "):
            if current_title is not None:
                sections.append({
                    "id": f"sec-{order:02d}",
                    "order": order,
                    "title": current_title,
                    "markdown": "\n".join(current_lines).strip(),
                })
            order += 1
            current_title = line[3:].strip()
            current_lines = []
        else:
            if current_title is None:
                # Header / envios metadata
                m_env = re.match(r"^\*\*(\d+º envio[^*]*)\*\*\s*(.+)$", line.strip())
                if m_env:
                    envios.append(f"{m_env.group(1)} {m_env.group(2)}".strip())
                elif re.match(r"^\|\s*\d+\s*\|", line.strip()):
                    parts = [p.strip() for p in line.strip().strip("|").split("|")]
                    if len(parts) >= 3:
                        envios.append(f"{parts[0]}º envio ({parts[1]}): {parts[2]}")
            else:
                current_lines.append(line)

    if current_title is not None:
        sections.append({
            "id": f"sec-{order:02d}",
            "order": order,
            "title": current_title,
            "markdown": "\n".join(current_lines).strip(),
        })

    return envios, sections


def parse_question_bank(filepath: Path, subject_slug: str):
    text = filepath.read_text(encoding="utf-8")

    # Split into questions body and gabarito
    gab_split = re.split(r"^## Gabarito comentado\s*$", text, maxsplit=1, flags=re.MULTILINE)
    body = gab_split[0]
    gab_text = gab_split[1] if len(gab_split) > 1 else ""

    # Parse gabarito and topic codes
    topic_codes = {}
    gabarito_map = {}
    current_topic_code = None

    for line in gab_text.splitlines():
        m_topic = re.match(r"^###\s+([A-Z])[\.\·\s]+(.+)$", line.strip())
        if m_topic:
            current_topic_code = m_topic.group(1).strip()
            topic_codes[current_topic_code] = m_topic.group(2).strip()
            continue

        if line.strip().startswith("|") and not line.strip().startswith("| ---") and not line.strip().startswith("| Nº"):
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) >= 3 and re.match(r"^[A-Z]\d+$", cols[0]):
                code = cols[0]
                ans = re.sub(r"\*", "", cols[1]).strip()
                exp = cols[2].strip()
                gabarito_map[code] = {
                    "answer": ans,
                    "explanation": exp,
                    "lawWarning": "⚠️" in exp,
                }

    # Parse topic table from header if present (Português)
    for line in body.splitlines():
        m_t = re.match(r"^\|\s*\*\*([A-Z])\*\*\s*\|\s*(.+?)\s*\|$", line.strip())
        if m_t and m_t.group(1) not in topic_codes:
            topic_codes[m_t.group(1)] = m_t.group(2).strip()

    # Parse questions day by day
    questions = []
    current_day = 1
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m_day = re.match(r"^##\s+Dia\s+(\d+)", line.strip())
        if m_day:
            current_day = int(m_day.group(1))
            i += 1
            continue

        m_q = re.match(r"^\*\*([A-Z]\d+)\.\*\*\s*(.+)$", line.strip())
        if m_q:
            code = m_q.group(1)
            prompt_lines = [m_q.group(2).strip()]
            options = []
            meta_line = ""
            i += 1

            while i < len(lines):
                l = lines[i]
                if re.match(r"^##\s+Dia\s+\d+", l.strip()) or re.match(r"^\*\*[A-Z]\d+\.\*\*", l.strip()):
                    break

                # Option line: - [ ] or - [x]
                m_opt = re.match(r"^- \[( |x|X)\]\s*(.+)$", l.strip())
                if m_opt:
                    opt_text = m_opt.group(2).strip()
                    m_letter = re.match(r"^([A-Ea-e])\)\s*(.+)$", opt_text)
                    if m_letter:
                        options.append({
                            "key": m_letter.group(1).upper(),
                            "text": m_letter.group(2).strip(),
                        })
                    elif opt_text.lower() in ("certo", "errado"):
                        options.append({
                            "key": "C" if opt_text.lower() == "certo" else "E",
                            "text": opt_text,
                        })
                    else:
                        options.append({
                            "key": str(len(options) + 1),
                            "text": opt_text,
                        })
                elif l.strip().startswith("*") and not options:
                    # Extra italicized prompt line
                    prompt_lines.append(l.strip())
                elif l.strip().startswith("*") and options:
                    meta_line = l.strip()
                elif l.strip() and not options:
                    prompt_lines.append(l.strip())
                i += 1

            full_prompt = "\n".join(prompt_lines).strip()
            is_ce = full_prompt.startswith("(C/E)") or (
                len(options) == 2 and {o["key"] for o in options} == {"C", "E"}
            )
            if full_prompt.startswith("(C/E)"):
                full_prompt = full_prompt[5:].strip()

            # Parse metadata
            board = ""
            organ = ""
            role = ""
            year = ""
            confidence = "Autoral"
            exam_url = ""

            if meta_line:
                m_link = re.search(r"\[[^\]]+\]\((https?://[^)]+)\)", meta_line)
                if m_link:
                    exam_url = m_link.group(1)
                clean_meta = re.sub(r"\s*·\s*\[[^\]]+\]\([^)]+\)", "", meta_line)
                clean_meta = clean_meta.strip("* ").strip()
                if clean_meta.lower() == "autoral":
                    confidence = "Autoral"
                    board = "Autoral"
                else:
                    parts = [p.strip() for p in clean_meta.split("·") if p.strip()]
                    if parts:
                        board = parts[0]
                    if len(parts) >= 2:
                        organ = parts[1]
                    for p in parts:
                        if re.match(r"^\d{4}$", p):
                            year = p
                        elif "oficial" in p.lower():
                            confidence = "Oficial"
                        elif "blog" in p.lower():
                            confidence = "Blog"
                        elif "não conferido" in p.lower():
                            confidence = "Não conferido"
                        elif "autoral" in p.lower():
                            confidence = "Autoral"
                    if len(parts) >= 3 and not re.match(r"^\d{4}$", parts[2]):
                        role = parts[2]

            gab = gabarito_map.get(code, {"answer": "", "explanation": "", "lawWarning": False})

            # Handle multi-item C/E like C5/C6 if options empty
            q_type = "ce" if is_ce else "mc"
            if not options and is_ce:
                options = [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}]

            questions.append({
                "id": f"{subject_slug}-{code.lower()}",
                "code": code,
                "day": current_day,
                "topicCode": code[0],
                "type": q_type,
                "prompt": full_prompt,
                "options": options,
                "answer": gab["answer"],
                "explanation": gab["explanation"],
                "board": board or "Autoral",
                "organ": organ,
                "role": role,
                "year": year,
                "confidence": confidence,
                "examUrl": exam_url,
                "lawWarning": gab["lawWarning"],
            })
            continue

        i += 1

    return topic_codes, questions


def parse_drills(filepath: Path):
    text = filepath.read_text(encoding="utf-8")
    # Split into current drill + previous drills
    parts = re.split(r"(?=^## Treino anterior )", text, flags=re.MULTILINE)
    drills = []

    for idx, block in enumerate(parts):
        lines = block.splitlines()
        is_current = idx == 0

        if is_current:
            day_num = 9
            title = "Dia 9"
            date_str = "04/12/2026"
            intro_lines = []
            for l in lines[1:10]:
                if l.startswith("## "):
                    break
                if l.strip() and not l.startswith("Dec "):
                    intro_lines.append(l.strip())
            intro = " ".join(intro_lines)
        else:
            header = lines[0].replace("## Treino anterior ", "").strip("()")
            m_d = re.search(r"Dia\s+(\d+)", header)
            day_num = int(m_d.group(1)) if m_d else (9 - idx)
            title = f"Dia {day_num}" if m_d else header
            date_str = header
            intro = header

        # Extract focus items, table exercises, VF blocks, checklist, and gabarito
        focus_items = []
        table_exercises = []
        vf_blocks = []
        checklist = []
        gabarito = {}

        sub_sections = re.split(r"(?=^## )", block, flags=re.MULTILINE)
        for sec in sub_sections:
            sec_lines = sec.splitlines()
            if not sec_lines or not sec_lines[0].startswith("## "):
                continue
            sec_head = sec_lines[0][3:].strip()
            sec_body = sec_lines[1:]

            if sec_head.lower().startswith("treino anterior"):
                continue

            if "foco de hoje" in sec_head.lower():
                for l in sec_body:
                    if l.strip().startswith("|") and not l.strip().startswith("| ---") and not l.strip().lower().startswith("| regra"):
                        cols = [c.strip() for c in l.strip().strip("|").split("|")]
                        if cols and cols[0]:
                            focus_items.append({
                                "rule": cols[0],
                                "example": cols[1] if len(cols) > 1 else "",
                            })
            elif "checklist" in sec_head.lower():
                for l in sec_body:
                    m_chk = re.match(r"^- \[( |x|X)\]\s*(.+)$", l.strip())
                    if m_chk:
                        checklist.append(m_chk.group(2).strip())
            elif "gabarito" in sec_head.lower():
                for l in sec_body:
                    if l.strip().startswith("|") and not l.strip().startswith("| ---") and not l.strip().lower().startswith("| item"):
                        cols = [c.strip() for c in l.strip().strip("|").split("|")]
                        if len(cols) >= 3:
                            gabarito[cols[0]] = {
                                "prompt": cols[1],
                                "answer": cols[2],
                            }
            else:
                # Could contain tables and/or checkboxes
                # Parse markdown tables inside this section
                t_idx = 0
                cur_headers = None
                cur_rows = []
                vf_items = []

                for l in sec_body:
                    s = l.strip()
                    if s.startswith("|"):
                        cols = [c.strip() for c in s.strip("|").split("|")]
                        if all(re.match(r"^-+$", c) for c in cols if c):
                            continue
                        if cur_headers is None:
                            cur_headers = cols
                        else:
                            cur_rows.append(cols)
                    else:
                        if cur_headers and cur_rows:
                            t_idx += 1
                            table_exercises.append({
                                "id": f"d{day_num}-t{len(table_exercises)+1}",
                                "title": sec_head,
                                "headers": cur_headers,
                                "rows": cur_rows,
                            })
                            cur_headers = None
                            cur_rows = []

                        m_vf = re.match(r"^- \[( |x|X)\]\s*(.+)$", s)
                        if m_vf:
                            vf_items.append(m_vf.group(2).strip())

                if cur_headers and cur_rows:
                    table_exercises.append({
                        "id": f"d{day_num}-t{len(table_exercises)+1}",
                        "title": sec_head,
                        "headers": cur_headers,
                        "rows": cur_rows,
                    })

                if vf_items:
                    # Extract section number prefix if present (e.g. "2. Transação...")
                    m_num = re.match(r"^(\d+)\.", sec_head)
                    sec_num = m_num.group(1) if m_num else str(len(vf_blocks) + 1)
                    vf_blocks.append({
                        "id": f"d{day_num}-vf{sec_num}",
                        "secNum": sec_num,
                        "title": sec_head,
                        "items": vf_items,
                    })

        # Enrich VF items with true/false from gabarito
        for blk in vf_blocks:
            enriched = []
            for item_i, statement in enumerate(blk["items"], start=1):
                key = f"{blk['secNum']}.{item_i}"
                gab_entry = gabarito.get(key, {})
                ans_text = gab_entry.get("answer", "")
                is_true = ans_text.lower().startswith("verdadeira") or ans_text.lower().startswith("certa") or ans_text.lower().startswith("sim")
                enriched.append({
                    "key": key,
                    "statement": statement,
                    "isTrue": is_true,
                    "explanation": ans_text,
                })
            blk["items"] = enriched

        drills.append({
            "id": f"drill-dia-{day_num:02d}" if idx == 0 or re.search(r"Dia\s+\d+", title) else f"drill-hist-{idx:02d}",
            "day": day_num,
            "date": date_str,
            "title": title,
            "intro": intro,
            "isCurrent": is_current,
            "focusItems": focus_items,
            "tableExercises": table_exercises,
            "vfBlocks": vf_blocks,
            "checklist": checklist,
            "gabarito": gabarito,
        })

    return drills


def build_memory_tables():
    return {
        "processo-penal": [
            {
                "id": "mt-flagrante-302",
                "order": 1,
                "title": "Art. 302 — As 3 situações de flagrante",
                "description": "Clique nas células ocultas para testar a memória antes de revelar.",
                "headers": ["Espécie", "Inciso", "Palavra-chave"],
                "rows": [
                    ["Próprio (perfeito, real)", "I e II", "está cometendo / acaba de cometer"],
                    ["Impróprio (quase-flagrante)", "III", "perseguido, logo após (sem limite de 24h)"],
                    ["Presumido (ficto, assimilado)", "IV", "encontrado, logo depois, com armas/instrumentos/objetos/papéis"],
                ],
            },
            {
                "id": "mt-temporaria-stf",
                "order": 2,
                "title": "Temporária — 5 requisitos cumulativos do STF (I-F-F-A-I)",
                "description": "ADIs 3360 e 4109 (2022): faltou 1, é ilegal.",
                "headers": ["Letra", "Requisito", "Pegadinha / Regra"],
                "rows": [
                    ["I", "Imprescindível para o IP", "Vedada para averiguações ou só por falta de residência fixa"],
                    ["F", "Fundadas razões de autoria", "Só nos crimes do art. 1º, III (rol taxativo, sem analogia)"],
                    ["F", "Fatos novos ou contemporâneos", "Não cabe por fato antigo"],
                    ["A", "Adequação à gravidade concreta", "Gravidade do fato + circunstâncias + condições pessoais"],
                    ["I", "Insuficiência das outras cautelares", "Arts. 319 e 320 do CPP não bastam"],
                ],
            },
            {
                "id": "mt-beneficios",
                "order": 3,
                "title": "Transação Penal × ANPP × Sursis Processual",
                "description": "Transação = TETO · ANPP e Sursis = PISO.",
                "headers": ["Instituto", "Critério da pena", "Exigências / Vedações"],
                "rows": [
                    ["Transação Penal (Lei 9.099)", "Máxima ≤ 2 anos (TETO)", "Não gera reincidência · Vedada na Maria da Penha"],
                    ["ANPP (CPP art. 28-A)", "Mínima < 4 anos (PISO)", "Sem violência/grave ameaça · Exige confissão formal · Vedado na Maria da Penha"],
                    ["Sursis Processual (art. 89)", "Mínima ≤ 1 ano (PISO)", "Na ação penal (oferece com a denúncia) · Vedado na Maria da Penha"],
                ],
            },
            {
                "id": "mt-progressao-comuns",
                "order": 4,
                "title": "Progressão de regime — Crimes comuns (LEP art. 112)",
                "description": "Decore a grade 16 / 20 / 25 / 30.",
                "headers": ["Perfil", "Sem violência / grave ameaça", "Com violência / grave ameaça"],
                "rows": [
                    ["Primário", "16% (ex.: furto simples)", "25% (ex.: roubo simples)"],
                    ["Reincidente", "20%", "30% (ex.: roubo reincidente)"],
                ],
            },
            {
                "id": "mt-lesao-degraus",
                "order": 5,
                "title": "Lesão Corporal — Grave (§1º) × Gravíssima (§2º)",
                "description": "Cebraspe adora trocar 'aceleração de parto' (grave) por 'aborto' (gravíssima).",
                "headers": ["Grau", "Hipóteses (CP art. 129)"],
                "rows": [
                    ["Grave (§1º)", "Incapacidade > 30 dias · Perigo de vida · Debilidade permanente · Aceleração de parto"],
                    ["Gravíssima (§2º)", "Incapacidade permanente para o trabalho · Enfermidade incurável · Perda/inutilização de membro · Deformidade permanente · Aborto"],
                ],
            },
            {
                "id": "mt-cadeia-custodia",
                "order": 6,
                "title": "Cadeia de Custódia — 10 etapas (RIF CAT RPAD)",
                "description": "CPP art. 158-B: começa com Preservação (158-A), etapas seguem a ordem.",
                "headers": ["Sigla", "Etapas"],
                "rows": [
                    ["RIF", "Reconhecimento · Isolamento · Fixação"],
                    ["CAT", "Coleta · Acondicionamento · Transporte"],
                    ["RPAD", "Recebimento · Processamento · Armazenamento · Descarte"],
                ],
            },
        ],
        "portugues": [
            {
                "id": "mt-referencias",
                "order": 1,
                "title": "Mapa das Referências (Coesão)",
                "description": "ANAfora = ANTES · CATAfora = CATA o que vem depois.",
                "headers": ["Tipo", "Aponta para", "Exemplo"],
                "rows": [
                    ["Endofórica · Anáfora", "Trás, dentro do texto", "Cláudia Raia, que..."],
                    ["Endofórica · Catáfora", "Frente, dentro do texto", "Só quero isto: paz."],
                    ["Exofórica", "Fora do texto (contexto)", "Aqui está frio."],
                ],
            },
            {
                "id": "mt-explicativa-restritiva",
                "order": 2,
                "title": "Oração Adjetiva Explicativa × Restritiva",
                "description": "Pegadinha nº 1 da Cebraspe: tirar vírgulas mantém gramática, mas MUDA o sentido.",
                "headers": ["Aspecto", "Explicativa", "Restritiva"],
                "rows": [
                    ["Pontuação", "Isolada (vírgulas, travessões, parênteses)", "Sem vírgula"],
                    ["Função", "Acrescenta info sobre TODO o antecedente", "Delimita UM GRUPO dentro do antecedente"],
                    ["Exemplo", "Os policiais, que estavam armados, entraram. (todos)", "Os policiais que estavam armados entraram. (só os armados)"],
                ],
            },
            {
                "id": "mt-conectivos-reescrita",
                "order": 3,
                "title": "Conectivos em Reescrita (Atenção Cebraspe)",
                "description": "Inserir conjunção nova quase sempre cria relação lógica que não existia.",
                "headers": ["Conectivo", "Relação que cria"],
                "rows": [
                    ["porque, já que, visto que, uma vez que", "Causa"],
                    ["embora, ainda que, mesmo que", "Concessão (contraste)"],
                    ["portanto, logo, por isso", "Conclusão / Consequência"],
                    ["se, caso, desde que", "Condição"],
                ],
            },
        ],
    }


def main():
    pp_envios, pp_sections = parse_summary(EXPORTS / "Resumo do caderno — Polícia Civil TO.md")
    pp_topics, pp_questions = parse_question_bank(EXPORTS / "Banco de questões — Polícia Civil TO.md", "pp")
    pp_drills = parse_drills(EXPORTS / "Treino do dia.md")

    pt_envios, pt_sections = parse_summary(EXPORTS / "Português e Interpretação de Texto — Resumo.md")
    pt_topics, pt_questions = parse_question_bank(EXPORTS / "Banco de questões — Português.md", "pt")

    memory_tables = build_memory_tables()

    data = {
        "generatedAt": "2026-12-04T23:25:00-03:00",
        "subjects": [
            {
                "id": "processo-penal",
                "slug": "processo-penal",
                "name": "Direito Processual Penal",
                "shortName": "Processo Penal",
                "icon": "Scale",
                "color": "amber",
                "order": 1,
                "envios": pp_envios,
                "topicCodes": pp_topics,
                "summarySections": pp_sections,
                "questions": pp_questions,
                "drills": pp_drills,
                "memoryTables": memory_tables["processo-penal"],
            },
            {
                "id": "portugues",
                "slug": "portugues",
                "name": "Português e Interpretação de Texto",
                "shortName": "Português",
                "icon": "BookOpen",
                "color": "sky",
                "order": 2,
                "envios": pt_envios,
                "topicCodes": pt_topics,
                "summarySections": pt_sections,
                "questions": pt_questions,
                "drills": [],
                "memoryTables": memory_tables["portugues"],
            },
        ],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Processo Penal: {len(pp_sections)} seções, {len(pp_questions)} questões, {len(pp_drills)} treinos, {len(memory_tables['processo-penal'])} tabelas")
    print(f"Português:      {len(pt_sections)} seções, {len(pt_questions)} questões, 0 treinos, {len(memory_tables['portugues'])} tabelas")
    print(f"Salvo em {OUT}")


if __name__ == "__main__":
    main()

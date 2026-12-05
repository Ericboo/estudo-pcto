import { getGenerativeModel, Schema, type FunctionDeclarationsTool, type Part } from 'firebase/ai';
import { ai } from './firebase';
import {
  upsertSummarySection,
  addQuestionsToSubject,
  upsertMemoryTable,
  upsertDrill,
} from './firestoreStore';
import type {
  Subject,
  QuestionAnswer,
  DrillAttempt,
  ChatMessage,
  Question,
  Drill,
} from '../types';

const GEMINI_MODEL = 'gemini-3.8-flash';

const tutorTools: FunctionDeclarationsTool = {
  functionDeclarations: [
    {
      name: 'upsert_summary_section',
      description:
        'Adiciona ou atualiza uma seção no resumo do caderno da matéria atual. Use estilo quadro do professor: tabelas comparativas, mnemônicos (🧠), pegadinhas Cebraspe (⚠️) e correções do caderno (✏️).',
      parameters: Schema.object({
        properties: {
          sectionId: Schema.string({
            description: 'ID da seção existente para atualizar (ex: "sec-02") ou novo ID slug (ex: "sec-14-novo-tema").',
          }),
          order: Schema.number({
            description: 'Número de ordem da seção (ex: 14).',
          }),
          title: Schema.string({
            description: 'Título curto da seção (ex: "14. Provas em espécie").',
          }),
          markdown: Schema.string({
            description:
              'Conteúdo em Markdown estilo quadro do professor (tabelas, listas curtas, blockquotes com ⚠️ Pegadinha, ✏️ Correção, 🧠 Mnemônico).',
          }),
        },
        required: ['sectionId', 'order', 'title', 'markdown'],
      }),
    },
    {
      name: 'upsert_memory_table',
      description:
        'Cria ou atualiza uma tabela interativa de memorização (flash-table) para a matéria atual.',
      parameters: Schema.object({
        properties: {
          tableId: Schema.string({
            description: 'ID slug da tabela (ex: "mt-prazos-ip").',
          }),
          order: Schema.number({
            description: 'Ordem da tabela na aba Memorização.',
          }),
          title: Schema.string({
            description: 'Título da tabela.',
          }),
          description: Schema.string({
            description: 'Dica curta ou mnemônico de 1 linha.',
          }),
          headers: Schema.array({
            items: Schema.string(),
            description: 'Cabeçalhos das colunas.',
          }),
          rows: Schema.array({
            items: Schema.array({ items: Schema.string() }),
            description: 'Linhas da tabela (array de arrays de strings).',
          }),
        },
        required: ['tableId', 'order', 'title', 'headers', 'rows'],
      }),
    },
    {
      name: 'add_questions',
      description:
        'Adiciona novas questões (estilo Cebraspe C/E ou múltipla escolha) ao banco de questões da matéria atual.',
      parameters: Schema.object({
        properties: {
          questions: Schema.array({
            items: Schema.object({
              properties: {
                code: Schema.string({ description: 'Código temático (ex: "A12", "C4").' }),
                day: Schema.number({ description: 'Dia do banco (ex: 9).' }),
                topicCode: Schema.string({ description: 'Letra do tema (ex: "A").' }),
                type: Schema.string({ description: '"ce" para Certo/Errado ou "mc" para múltipla escolha.' }),
                prompt: Schema.string({ description: 'Enunciado completo (em Português autoral, inclua o texto inteiro).' }),
                options: Schema.array({
                  items: Schema.object({
                    properties: {
                      key: Schema.string({ description: '"C" / "E" ou "A".."E".' }),
                      text: Schema.string({ description: 'Texto da opção.' }),
                    },
                    required: ['key', 'text'],
                  }),
                }),
                answer: Schema.string({ description: 'Gabarito ("C", "E", ou letra "A".."E").' }),
                explanation: Schema.string({ description: 'Comentário curto explicando o porquê e a pegadinha.' }),
                board: Schema.string({ description: 'Banca ou "Autoral".' }),
                confidence: Schema.string({ description: '"Autoral", "Oficial", "Blog" ou "Não conferido".' }),
              },
              required: ['code', 'day', 'topicCode', 'type', 'prompt', 'options', 'answer', 'explanation'],
            }),
          }),
        },
        required: ['questions'],
      }),
    },
    {
      name: 'create_drill',
      description:
        'Cria um novo treino diário de memorização focado nos erros recentes do Eric na matéria atual.',
      parameters: Schema.object({
        properties: {
          day: Schema.number({ description: 'Número do dia do treino (ex: 10).' }),
          title: Schema.string({ description: 'Título do treino (ex: "Dia 10").' }),
          intro: Schema.string({ description: 'Resumo rápido do foco do treino de hoje.' }),
          focusItems: Schema.array({
            items: Schema.object({
              properties: {
                rule: Schema.string({ description: 'Regra-chave.' }),
                example: Schema.string({ description: 'Exemplo prático.' }),
              },
              required: ['rule'],
            }),
          }),
          vfTitle: Schema.string({ description: 'Título do bloco de afirmações V/F.' }),
          vfItems: Schema.array({
            items: Schema.object({
              properties: {
                statement: Schema.string({ description: 'Afirmação para julgar V/F.' }),
                isTrue: Schema.boolean({ description: 'true se verdadeira, false se falsa.' }),
                explanation: Schema.string({ description: 'Explicação curta para o gabarito.' }),
              },
              required: ['statement', 'isTrue', 'explanation'],
            }),
          }),
          checklist: Schema.array({
            items: Schema.string(),
            description: 'Itens do checklist de domínio.',
          }),
        },
        required: ['day', 'title', 'intro', 'vfTitle', 'vfItems'],
      }),
    },
  ],
};

function buildSystemInstruction(
  subject: Subject,
  answers: Record<string, QuestionAnswer>,
  drillAttempts: Record<string, DrillAttempt>
): string {
  const sectionsOutline = subject.summarySections
    .map((s) => `- [${s.id}] (ordem ${s.order}) ${s.title}`)
    .join('\n');

  const errorQuestions = subject.questions
    .filter((q) => answers[q.id]?.inErrorBook)
    .slice(0, 12)
    .map((q) => `- ${q.code} (${q.topicCode}): ${q.prompt.slice(0, 140)}... [Gab: ${q.answer}]`)
    .join('\n');

  // Collect drill & flash-table errors for this subject and detect recurring mistakes
  const subjectDrillIds = new Set([
    ...subject.drills.map((d) => d.id),
    ...subject.memoryTables.map((mt) => `flash-${mt.id}`),
  ]);

  const relevantAttempts = Object.entries(drillAttempts)
    .filter(([id]) => subjectDrillIds.has(id))
    .sort((a, b) => (b[1].completedAt || '').localeCompare(a[1].completedAt || ''));

  const errorFreq = new Map<string, number>();
  const recentDrillLines: string[] = [];

  for (const [id, att] of relevantAttempts.slice(0, 8)) {
    const wrong = att.wrongItems || [];
    recentDrillLines.push(
      `- ${id}: ${att.score}/${att.total} (${wrong.length} erro(s)/Não sei)${wrong.length ? '\n  ' + wrong.slice(0, 8).join('\n  ') : ''}`
    );
    for (const w of wrong) {
      const normalized = w.split(':')[0].trim();
      errorFreq.set(normalized, (errorFreq.get(normalized) || 0) + 1);
    }
  }

  const recurringErrors = Array.from(errorFreq.entries())
    .filter(([, count]) => count >= 2)
    .map(([label, count]) => `- ${label} (errou ${count}x)`)
    .join('\n');

  const maxDay = subject.questions.reduce((m, q) => Math.max(m, q.day), 1);
  const maxDrillDay = subject.drills.reduce((m, d) => Math.max(m, d.day), 0);

  return `Você é o Tutor IA particular do Eric para o concurso da Polícia Civil do Tocantins (PC-TO — cargo Perito Oficial, banca foco Cebraspe).
Matéria atual: ${subject.name} (slug: ${subject.slug}).

REGRAS PEDAGÓGICAS DO ERIC:
1. Responda em português do Brasil, de forma direta, concisa e "estilo quadro do professor" (tabelas comparativas curtas, listas, mnemônicos 🧠, pegadinhas ⚠️ e correções ✏️). Evite blocos longos de texto corrido.
2. Quando o Eric enviar foto do caderno ou do quadro da aula: transcreva o conteúdo, verifique possíveis erros frente à legislação/jurisprudência atual e use a ferramenta upsert_summary_section (e upsert_memory_table se houver tabela boa de decorar) para gravar direto no banco!
3. Quando corrigir treinos de memorização ou tabelas flash: aponte cada erro e cada item marcado como "Não sei", destaque quais erros são REITERADOS, e dê um mini-plano direto do que revisar hoje.
4. Em Português, dê atenção especial a questões de REESCRITA da Cebraspe (troca de conectivos/vírgulas que mudam sentido). Em questões autorais de Português, sempre inclua o texto completo.
5. Sempre destaque pegadinhas clássicas da Cebraspe (palavras absolutas como "exclusiva", "sempre", "somente").

CONTEXTO ATUAL DA MATÉRIA NO FIRESTORE:
Seções existentes no Resumo (${subject.summarySections.length}):
${sectionsOutline || '(nenhuma seção ainda)'}

Próximo dia sugerido para questões: Dia ${maxDay + 1} (ou adicione ao Dia ${maxDay}).
Próximo dia sugerido para treino de memorização: Dia ${maxDrillDay + 1}.
Total de tabelas de memorização atuais: ${subject.memoryTables.length}.

Questões atualmente no Caderno de Erros do Eric nesta matéria:
${errorQuestions || '(nenhuma questão errada registrada ainda)'}

Histórico recente de Treinos de Memorização e Tabelas Flash:
${recentDrillLines.join('\n') || '(nenhum treino concluído ainda)'}

Erros REITERADOS nos treinos:
${recurringErrors || '(nenhum erro reiterado detectado ainda)'}`;
}

export async function fileToGenerativePart(file: File): Promise<Part> {
  const base64 = await new Promise<string>((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => {
      const result = reader.result as string;
      resolve(result.split(',')[1] || '');
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });

  return {
    inlineData: {
      data: base64,
      mimeType: file.type || 'image/jpeg',
    },
  };
}

export interface TutorResponse {
  text: string;
  toolActions: string[];
  mutatedData: boolean;
}

export async function sendTutorMessage(params: {
  subject: Subject;
  answers: Record<string, QuestionAnswer>;
  drillAttempts: Record<string, DrillAttempt>;
  history: ChatMessage[];
  userText: string;
  imageFile?: File | null;
  uid?: string;
}): Promise<TutorResponse> {
  if (!ai) {
    throw new Error(
      'Firebase AI Logic ainda não está configurado neste ambiente. Conecte o projeto Firebase para ativar o Tutor IA.'
    );
  }

  const { subject, answers, drillAttempts, history, userText, imageFile, uid } = params;

  const model = getGenerativeModel(ai, {
    model: GEMINI_MODEL,
    systemInstruction: buildSystemInstruction(subject, answers, drillAttempts),
    tools: [tutorTools],
  });

  const chatHistory = history.slice(-16).map((m) => ({
    role: m.role,
    parts: [{ text: m.text }],
  }));

  const chat = model.startChat({ history: chatHistory });

  const userParts: Array<string | Part> = [];
  if (userText.trim()) userParts.push(userText.trim());
  if (imageFile) {
    userParts.push(await fileToGenerativePart(imageFile));
  }

  let result = await chat.sendMessage(userParts);
  const toolActions: string[] = [];
  let mutatedData = false;

  // Handle up to 4 rounds of function calls
  for (let round = 0; round < 4; round++) {
    const calls = result.response.functionCalls();
    if (!calls || calls.length === 0) break;

    const functionResponses: Part[] = [];

    for (const call of calls) {
      const args = (call.args || {}) as Record<string, unknown>;
      try {
        if (call.name === 'upsert_summary_section') {
          const sectionId = String(args.sectionId || `sec-${Date.now()}`);
          const order = Number(args.order || subject.summarySections.length + 1);
          const title = String(args.title || 'Novo tópico');
          const markdown = String(args.markdown || '');

          await upsertSummarySection(subject.id, { id: sectionId, order, title, markdown }, uid);
          mutatedData = true;
          toolActions.push(`Resumo atualizado: "${title}"`);
          functionResponses.push({
            functionResponse: {
              name: call.name,
              response: { ok: true, sectionId, title },
            },
          });
        } else if (call.name === 'upsert_memory_table') {
          const tableId = String(args.tableId || `mt-${Date.now()}`);
          const order = Number(args.order || subject.memoryTables.length + 1);
          const title = String(args.title || 'Tabela de memorização');
          const description = String(args.description || '');
          const headers = Array.isArray(args.headers) ? args.headers.map(String) : [];
          const rows = Array.isArray(args.rows)
            ? args.rows.map((r) => (Array.isArray(r) ? r.map(String) : []))
            : [];

          await upsertMemoryTable(
            subject.id,
            { id: tableId, order, title, description, headers, rows },
            uid
          );
          mutatedData = true;
          toolActions.push(`Tabela de memorização salva: "${title}"`);
          functionResponses.push({
            functionResponse: {
              name: call.name,
              response: { ok: true, tableId, title },
            },
          });
        } else if (call.name === 'add_questions') {
          const rawList = Array.isArray(args.questions) ? args.questions : [];
          const parsed: Question[] = rawList.map((raw: Record<string, unknown>, idx: number) => {
            const code = String(raw.code || `Q${Date.now()}-${idx}`);
            const qType = raw.type === 'mc' ? 'mc' : 'ce';
            const opts = Array.isArray(raw.options)
              ? raw.options.map((o: Record<string, unknown>) => ({
                  key: String(o.key || ''),
                  text: String(o.text || ''),
                }))
              : qType === 'ce'
                ? [
                    { key: 'C', text: 'Certo' },
                    { key: 'E', text: 'Errado' },
                  ]
                : [];
            return {
              id: `${subject.slug}-${code.toLowerCase()}-${Date.now().toString(36)}`,
              code,
              day: Number(raw.day || 1),
              topicCode: String(raw.topicCode || code[0] || 'A'),
              type: qType,
              prompt: String(raw.prompt || ''),
              options: opts,
              answer: String(raw.answer || 'C'),
              explanation: String(raw.explanation || ''),
              board: String(raw.board || 'Autoral'),
              confidence: String(raw.confidence || 'Autoral'),
            };
          });

          if (parsed.length > 0) {
            await addQuestionsToSubject(subject.id, parsed, uid);
            mutatedData = true;
            toolActions.push(`${parsed.length} questão(ões) adicionada(s) ao Banco`);
          }
          functionResponses.push({
            functionResponse: {
              name: call.name,
              response: { ok: true, count: parsed.length },
            },
          });
        } else if (call.name === 'create_drill') {
          const day = Number(args.day || subject.drills.length + 1);
          const title = String(args.title || `Dia ${day}`);
          const intro = String(args.intro || '');
          const focusItems = Array.isArray(args.focusItems)
            ? args.focusItems.map((f: Record<string, unknown>) => ({
                rule: String(f.rule || ''),
                example: String(f.example || ''),
              }))
            : [];
          const vfTitle = String(args.vfTitle || '1. Verdadeiro ou Falso');
          const rawVf = Array.isArray(args.vfItems) ? args.vfItems : [];
          const vfItems = rawVf.map((item: Record<string, unknown>, idx: number) => ({
            key: `1.${idx + 1}`,
            statement: String(item.statement || ''),
            isTrue: Boolean(item.isTrue),
            explanation: String(item.explanation || ''),
          }));
          const checklist = Array.isArray(args.checklist) ? args.checklist.map(String) : [];

          const drill: Drill = {
            id: `drill-dia-${String(day).padStart(2, '0')}-${Date.now().toString(36)}`,
            day,
            date: new Date().toLocaleDateString('pt-BR'),
            title,
            intro,
            isCurrent: true,
            focusItems,
            tableExercises: [],
            vfBlocks: vfItems.length
              ? [{ id: `d${day}-vf1`, secNum: '1', title: vfTitle, items: vfItems }]
              : [],
            checklist,
            gabarito: Object.fromEntries(
              vfItems.map((it) => [
                it.key,
                {
                  prompt: it.statement.slice(0, 60),
                  answer: `${it.isTrue ? 'Verdadeira' : 'Falsa'}: ${it.explanation}`,
                },
              ])
            ),
          };

          await upsertDrill(subject.id, drill, uid);
          mutatedData = true;
          toolActions.push(`Treino de memorização criado: "${title}"`);
          functionResponses.push({
            functionResponse: {
              name: call.name,
              response: { ok: true, drillId: drill.id, title },
            },
          });
        }
      } catch (err) {
        functionResponses.push({
          functionResponse: {
            name: call.name,
            response: { ok: false, error: err instanceof Error ? err.message : String(err) },
          },
        });
      }
    }

    result = await chat.sendMessage(functionResponses);
  }

  return {
    text: result.response.text() || 'Pronto! Atualizações aplicadas no seu banco de estudos.',
    toolActions,
    mutatedData,
  };
}

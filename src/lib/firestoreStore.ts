import {
  collection,
  doc,
  deleteDoc,
  getDoc,
  getDocs,
  setDoc,
  writeBatch,
  orderBy,
  query,
} from 'firebase/firestore';
import { db, isFirebaseConfigured } from './firebase';
import seedDataRaw from '../data/seedData.json';
import type {
  Subject,
  SummarySection,
  Question,
  Drill,
  MemoryTable,
  QuestionAnswer,
  DrillAttempt,
  ChatMessage,
  DailyPlan,
  SubjectReviewState,
} from '../types';

const LS_KEYS = {
  subjects: 'estudo_pcto_subjects_v1',
  answers: 'estudo_pcto_answers_v1',
  drills: 'estudo_pcto_drills_v1',
  chats: 'estudo_pcto_chats_v1',
  dailyPlans: 'estudo_pcto_daily_plans_v1',
  reviewQueue: 'estudo_pcto_review_queue_v1',
};

export function getSeedSubjects(): Subject[] {
  return (seedDataRaw as unknown as { subjects: Subject[] }).subjects;
}

function nowIso(): string {
  return new Date().toISOString();
}

function normalizeYear(y?: string | number): number | null {
  if (y === undefined || y === null || y === '') return null;
  const n = typeof y === 'number' ? y : parseInt(y, 10);
  if (Number.isNaN(n) || n < 1990 || n > 2100) return null;
  return n;
}

function normalizeLawWarning(lw?: boolean | string): string {
  if (!lw) return '';
  if (typeof lw === 'string') return lw.slice(0, 5000);
  return 'Atenção: verifique atualização legislativa no comentário.';
}

/**
 * Firestore não aceita arrays aninhados (string[][]).
 * Convertemos para Array<{ cells: string[] }> ao gravar e restauramos ao ler.
 */
function serializeRows(rows: string[][]): Array<{ cells: string[] }> {
  return (rows || []).map((r) => ({ cells: Array.isArray(r) ? r.map(String) : [] }));
}

function deserializeRows(raw: unknown): string[][] {
  if (!Array.isArray(raw)) return [];
  return raw.map((item) => {
    if (Array.isArray(item)) return item.map(String);
    if (item && typeof item === 'object' && Array.isArray((item as { cells?: unknown }).cells)) {
      return ((item as { cells: unknown[] }).cells).map(String);
    }
    return [];
  });
}

/**
 * Carrega todas as matérias + subcoleções do Firestore (ou fallback localStorage/seed).
 */
export async function loadAllSubjects(uid?: string): Promise<Subject[]> {
  if (!isFirebaseConfigured || !db || !uid) {
    const seed = getSeedSubjects();
    const cached = localStorage.getItem(LS_KEYS.subjects);
    if (cached) {
      try {
        const parsed = JSON.parse(cached) as Subject[];
        // Garante inclusão ou atualização automática da matéria 'redes' (com Aula do Zero + Áudio) no cache local
        const seedRedes = seed.find((s) => s.id === 'redes');
        if (seedRedes) {
          const rdIdx = parsed.findIndex((s) => s.id === 'redes');
          if (rdIdx === -1) {
            parsed.push(seedRedes);
            localStorage.setItem(LS_KEYS.subjects, JSON.stringify(parsed));
          } else if (!parsed[rdIdx].summarySections.some((sec) => Boolean(sec.audioPath))) {
            parsed[rdIdx] = seedRedes;
            localStorage.setItem(LS_KEYS.subjects, JSON.stringify(parsed));
          }
        }
        return parsed;
      } catch {
        // ignore
      }
    }
    localStorage.setItem(LS_KEYS.subjects, JSON.stringify(seed));
    return seed;
  }

  const subjectsSnap = await getDocs(
    query(collection(db, 'subjects'), orderBy('order', 'asc'))
  );

  if (subjectsSnap.empty) {
    // Auto-seed on first login!
    const seed = getSeedSubjects();
    await seedSubjectsToFirestore(seed);
    return seed;
  }

  const subjects: Subject[] = [];
  for (const sDoc of subjectsSnap.docs) {
    const data = sDoc.data();
    const subjectId = sDoc.id;

    const [secSnap, qSnap, dSnap, mtSnap] = await Promise.all([
      getDocs(query(collection(db, 'subjects', subjectId, 'summarySections'), orderBy('order', 'asc'))),
      getDocs(collection(db, 'subjects', subjectId, 'questions')),
      getDocs(collection(db, 'subjects', subjectId, 'drills')),
      getDocs(query(collection(db, 'subjects', subjectId, 'memoryTables'), orderBy('order', 'asc'))),
    ]);

    const summarySections: SummarySection[] = secSnap.docs.map((d) => ({
      id: d.id,
      order: d.data().order ?? 0,
      title: d.data().title ?? '',
      markdown: d.data().markdown ?? '',
      lessonMarkdown: d.data().lessonMarkdown ?? '',
      audioPath: d.data().audioPath ?? '',
    }));

    const questions: Question[] = qSnap.docs
      .map((d) => {
        const qd = d.data();
        return {
          id: d.id,
          code: qd.code ?? d.id,
          day: qd.day ?? 1,
          topicCode: qd.topicCode ?? 'A',
          type: (qd.type === 'mc' || qd.type === 'ME' ? 'mc' : 'ce') as 'ce' | 'mc',
          prompt: qd.prompt ?? '',
          baseText: qd.baseText ?? '',
          options: Array.isArray(qd.options) ? qd.options : [],
          answer: qd.answer ?? '',
          explanation: qd.explanation ?? '',
          board: qd.board ?? 'Autoral',
          organ: qd.organ ?? '',
          role: qd.role ?? '',
          year: qd.year ?? '',
          confidence: qd.confidence ?? 'Autoral',
          examUrl: qd.examUrl ?? '',
          lawWarning: qd.lawWarning ?? '',
        };
      })
      .sort((a, b) => a.day - b.day || a.code.localeCompare(b.code));

    const drills: Drill[] = dSnap.docs
      .map((d) => {
        const dd = d.data();
        const rawTables = Array.isArray(dd.tableExercises) ? dd.tableExercises : [];
        return {
          id: d.id,
          day: dd.day ?? 1,
          date: dd.date ?? '',
          title: dd.title ?? `Dia ${dd.day ?? 1}`,
          intro: dd.intro ?? '',
          isCurrent: Boolean(dd.isCurrent),
          focusItems: Array.isArray(dd.focusItems) ? dd.focusItems : [],
          tableExercises: rawTables.map((te: Record<string, unknown>) => ({
            id: String(te.id ?? ''),
            title: String(te.title ?? ''),
            headers: Array.isArray(te.headers) ? te.headers.map(String) : [],
            rows: deserializeRows(te.rows),
            ...(te.cellOptions && typeof te.cellOptions === 'object'
              ? { cellOptions: te.cellOptions as Record<string, string[]> }
              : {}),
          })),
          vfBlocks: Array.isArray(dd.vfBlocks) ? dd.vfBlocks : [],
          checklist: Array.isArray(dd.checklist) ? dd.checklist : [],
          gabarito: dd.gabarito ?? {},
        };
      })
      .sort((a, b) => (b.isCurrent ? 1 : 0) - (a.isCurrent ? 1 : 0) || b.day - a.day);

    const memoryTables: MemoryTable[] = mtSnap.docs.map((d) => {
      const md = d.data();
      return {
        id: d.id,
        order: md.order ?? 0,
        title: md.title ?? '',
        description: md.description ?? '',
        headers: Array.isArray(md.headers) ? md.headers : [],
        rows: deserializeRows(md.rows),
        ...(md.cellOptions && typeof md.cellOptions === 'object'
          ? { cellOptions: md.cellOptions as Record<string, string[]> }
          : {}),
      };
    });

    subjects.push({
      id: subjectId,
      slug: data.slug ?? subjectId,
      name: data.name ?? subjectId,
      shortName: data.shortName ?? data.name ?? subjectId,
      icon: data.icon ?? 'BookOpen',
      color: data.color ?? 'amber',
      order: data.order ?? 0,
      envios: Array.isArray(data.envios) ? data.envios : [],
      topicCodes: data.topicCodes ?? {},
      summarySections,
      questions,
      drills,
      memoryTables,
    });
  }

  const totalContent = subjects.reduce(
    (acc, s) => acc + s.summarySections.length + s.questions.length,
    0
  );
  if (totalContent === 0) {
    // Recupera caso o primeiro seed tenha sido interrompido parcialmente
    const seed = getSeedSubjects();
    await seedSubjectsToFirestore(seed);
    return seed;
  }

  // Sincronização automática da atualização completa de Português (caderno 30/11 a 02/12)
  const ptIdx = subjects.findIndex((s) => s.id === 'portugues');
  if (ptIdx !== -1) {
    const hasNewPt = (subjects[ptIdx].envios || []).some((e) => e.includes('02/12/2026'));
    if (!hasNewPt) {
      const seedPt = getSeedSubjects().find((s) => s.id === 'portugues');
      if (seedPt) {
        await deleteSubject('portugues', uid);
        await seedSubjectsToFirestore([seedPt]);
        subjects[ptIdx] = seedPt;
      }
    }
  }

  // Sincronização automática da matéria 'redes' (inclui atualização com Aula do Zero + Áudio MP3)
  const seedRedes = getSeedSubjects().find((s) => s.id === 'redes');
  if (seedRedes) {
    const rdIdx = subjects.findIndex((s) => s.id === 'redes');
    if (rdIdx === -1) {
      await seedSubjectsToFirestore([seedRedes]);
      subjects.push(seedRedes);
      subjects.sort((a, b) => a.order - b.order);
    } else if (!subjects[rdIdx].summarySections.some((sec) => Boolean(sec.audioPath))) {
      await deleteSubject('redes', uid);
      await seedSubjectsToFirestore([seedRedes]);
      subjects[rdIdx] = seedRedes;
    }
  }

  // Correção automática das 7 questões com alternativas quebradas em Processo Penal (sem apagar histórico)
  const ppIdx = subjects.findIndex((s) => s.id === 'processo-penal');
  if (ppIdx !== -1) {
    const patchedIds = ['pp-i14', 'pp-b11', 'pp-b8', 'pp-k7', 'pp-c5', 'pp-c6', 'pp-f3'];
    const needsPatch = subjects[ppIdx].questions.some(
      (q) =>
        (q.id === 'pp-i14' && q.options[0]?.key !== 'C') ||
        (q.id === 'pp-b11' && q.options[0]?.key !== 'C') ||
        (q.id === 'pp-b8' && q.options[0]?.key !== 'C') ||
        (q.id === 'pp-k7' && q.options[0]?.key !== 'C') ||
        (q.id === 'pp-c5' && q.answer !== 'C') ||
        (q.id === 'pp-c6' && q.answer !== 'B') ||
        (q.id === 'pp-f3' && q.answer !== 'B')
    );
    if (needsPatch) {
      const seedPp = getSeedSubjects().find((s) => s.id === 'processo-penal');
      if (seedPp) {
        const fixes = seedPp.questions.filter((q) => patchedIds.includes(q.id));
        if (fixes.length > 0) {
          await addQuestionsToSubject('processo-penal', fixes, uid);
          const fixMap = new Map(fixes.map((q) => [q.id, q]));
          subjects[ppIdx] = {
            ...subjects[ppIdx],
            questions: subjects[ppIdx].questions.map((q) => fixMap.get(q.id) ?? q),
          };
        }
      }
    }
  }

  return subjects;
}

/**
 * Popula o Firestore respeitando 100% o schema das firestore.rules.
 */
export async function seedSubjectsToFirestore(subjects: Subject[]): Promise<void> {
  if (!db) return;
  const ts = nowIso();

  for (const subj of subjects) {
    await setDoc(doc(db, 'subjects', subj.id), {
      slug: subj.slug,
      name: subj.name,
      shortName: subj.shortName,
      icon: subj.icon,
      color: subj.color,
      order: subj.order,
      envios: subj.envios,
      topicCodes: subj.topicCodes,
      updatedAt: ts,
    });

    // Write subcollections in batches (max 400 ops per batch)
    const ops: Array<{ ref: ReturnType<typeof doc>; data: Record<string, unknown> }> = [];

    for (const sec of subj.summarySections) {
      const secData: Record<string, unknown> = {
        order: sec.order,
        title: sec.title,
        markdown: sec.markdown,
        updatedAt: ts,
      };
      if (sec.lessonMarkdown) secData.lessonMarkdown = sec.lessonMarkdown;
      if (sec.audioPath) secData.audioPath = sec.audioPath;
      ops.push({
        ref: doc(db, 'subjects', subj.id, 'summarySections', sec.id),
        data: secData,
      });
    }

    for (const q of subj.questions) {
      const qData: Record<string, unknown> = {
        code: q.code,
        day: q.day,
        topicCode: q.topicCode,
        type: q.type,
        prompt: q.prompt,
        baseText: q.baseText || '',
        options: q.options,
        answer: q.answer || 'C',
        explanation: q.explanation || '',
        board: q.board || 'Autoral',
        organ: q.organ || '',
        role: q.role || '',
        confidence: q.confidence || 'Autoral',
        examUrl: q.examUrl || '',
        lawWarning: normalizeLawWarning(q.lawWarning),
        updatedAt: ts,
      };
      const yr = normalizeYear(q.year);
      if (yr !== null) qData.year = yr;

      ops.push({
        ref: doc(db, 'subjects', subj.id, 'questions', q.id),
        data: qData,
      });
    }

    for (const d of subj.drills) {
      ops.push({
        ref: doc(db, 'subjects', subj.id, 'drills', d.id),
        data: {
          day: d.day,
          date: (d.date || '').slice(0, 40),
          title: d.title,
          intro: d.intro,
          focusItems: d.focusItems,
          tableExercises: d.tableExercises.map((te) => ({
            id: te.id,
            title: te.title,
            headers: te.headers,
            rows: serializeRows(te.rows),
            ...(te.cellOptions ? { cellOptions: te.cellOptions } : {}),
          })),
          vfBlocks: d.vfBlocks,
          checklist: d.checklist,
          gabarito: d.gabarito,
          isCurrent: d.isCurrent,
          updatedAt: ts,
        },
      });
    }

    for (const mt of subj.memoryTables) {
      ops.push({
        ref: doc(db, 'subjects', subj.id, 'memoryTables', mt.id),
        data: {
          order: mt.order,
          title: mt.title,
          description: mt.description,
          headers: mt.headers,
          rows: serializeRows(mt.rows),
          updatedAt: ts,
        },
      });
    }

    for (let i = 0; i < ops.length; i += 350) {
      const batch = writeBatch(db);
      for (const op of ops.slice(i, i + 350)) {
        batch.set(op.ref, op.data);
      }
      await batch.commit();
    }
  }
}

export async function createNewSubject(subject: Subject, uid?: string): Promise<void> {
  if (!isFirebaseConfigured || !db || !uid) {
    const current = await loadAllSubjects();
    const updated = [...current, subject];
    localStorage.setItem(LS_KEYS.subjects, JSON.stringify(updated));
    return;
  }

  await setDoc(doc(db, 'subjects', subject.id), {
    slug: subject.slug,
    name: subject.name,
    shortName: subject.shortName,
    icon: subject.icon,
    color: subject.color,
    order: subject.order,
    envios: subject.envios,
    topicCodes: subject.topicCodes,
    updatedAt: nowIso(),
  });
}

export async function deleteSubject(subjectId: string, uid?: string): Promise<void> {
  if (!isFirebaseConfigured || !db || !uid) {
    const current = await loadAllSubjects();
    const updated = current.filter((s) => s.id !== subjectId);
    localStorage.setItem(LS_KEYS.subjects, JSON.stringify(updated));
    return;
  }

  const subcols = ['summarySections', 'questions', 'drills', 'memoryTables'] as const;
  const refsToDelete: Array<ReturnType<typeof doc>> = [];

  for (const colName of subcols) {
    const snap = await getDocs(collection(db, 'subjects', subjectId, colName));
    for (const d of snap.docs) {
      refsToDelete.push(d.ref);
    }
  }

  for (let i = 0; i < refsToDelete.length; i += 350) {
    const batch = writeBatch(db);
    for (const r of refsToDelete.slice(i, i + 350)) {
      batch.delete(r);
    }
    await batch.commit();
  }

  await deleteDoc(doc(db, 'subjects', subjectId));
}

export async function upsertSummarySection(
  subjectId: string,
  section: SummarySection,
  uid?: string
): Promise<void> {
  if (!isFirebaseConfigured || !db || !uid) {
    const subjects = await loadAllSubjects();
    const next = subjects.map((s) => {
      if (s.id !== subjectId) return s;
      const exists = s.summarySections.some((x) => x.id === section.id);
      const summarySections = exists
        ? s.summarySections.map((x) => (x.id === section.id ? section : x))
        : [...s.summarySections, section].sort((a, b) => a.order - b.order);
      return { ...s, summarySections };
    });
    localStorage.setItem(LS_KEYS.subjects, JSON.stringify(next));
    return;
  }

  const payload: Record<string, unknown> = {
    order: section.order,
    title: section.title,
    markdown: section.markdown,
    updatedAt: nowIso(),
  };
  if (section.lessonMarkdown) payload.lessonMarkdown = section.lessonMarkdown;
  if (section.audioPath) payload.audioPath = section.audioPath;
  await setDoc(doc(db, 'subjects', subjectId, 'summarySections', section.id), payload);
}

export async function addQuestionsToSubject(
  subjectId: string,
  newQuestions: Question[],
  uid?: string
): Promise<void> {
  if (!isFirebaseConfigured || !db || !uid) {
    const subjects = await loadAllSubjects();
    const next = subjects.map((s) => {
      if (s.id !== subjectId) return s;
      const map = new Map(s.questions.map((q) => [q.id, q]));
      for (const q of newQuestions) map.set(q.id, q);
      return { ...s, questions: Array.from(map.values()) };
    });
    localStorage.setItem(LS_KEYS.subjects, JSON.stringify(next));
    return;
  }

  const batch = writeBatch(db);
  const ts = nowIso();
  for (const q of newQuestions) {
    const qData: Record<string, unknown> = {
      code: q.code,
      day: q.day,
      topicCode: q.topicCode,
      type: q.type,
      prompt: q.prompt,
      baseText: q.baseText || '',
      options: q.options,
      answer: q.answer || 'C',
      explanation: q.explanation || '',
      board: q.board || 'Autoral',
      organ: q.organ || '',
      role: q.role || '',
      confidence: q.confidence || 'Autoral',
      examUrl: q.examUrl || '',
      lawWarning: normalizeLawWarning(q.lawWarning),
      updatedAt: ts,
    };
    const yr = normalizeYear(q.year);
    if (yr !== null) qData.year = yr;

    batch.set(doc(db, 'subjects', subjectId, 'questions', q.id), qData);
  }
  await batch.commit();
}

export async function upsertMemoryTable(
  subjectId: string,
  table: MemoryTable,
  uid?: string
): Promise<void> {
  if (!isFirebaseConfigured || !db || !uid) {
    const subjects = await loadAllSubjects();
    const next = subjects.map((s) => {
      if (s.id !== subjectId) return s;
      const exists = s.memoryTables.some((x) => x.id === table.id);
      const memoryTables = exists
        ? s.memoryTables.map((x) => (x.id === table.id ? table : x))
        : [...s.memoryTables, table].sort((a, b) => a.order - b.order);
      return { ...s, memoryTables };
    });
    localStorage.setItem(LS_KEYS.subjects, JSON.stringify(next));
    return;
  }

  await setDoc(doc(db, 'subjects', subjectId, 'memoryTables', table.id), {
    order: table.order,
    title: table.title,
    description: table.description,
    headers: table.headers,
    rows: serializeRows(table.rows),
    ...(table.cellOptions ? { cellOptions: table.cellOptions } : {}),
    updatedAt: nowIso(),
  });
}

export async function upsertDrill(
  subjectId: string,
  drill: Drill,
  uid?: string
): Promise<void> {
  if (!isFirebaseConfigured || !db || !uid) {
    const subjects = await loadAllSubjects();
    const next = subjects.map((s) => {
      if (s.id !== subjectId) return s;
      const others = s.drills.map((d) =>
        drill.isCurrent ? { ...d, isCurrent: false } : d
      );
      const exists = others.some((x) => x.id === drill.id);
      const drills = exists
        ? others.map((x) => (x.id === drill.id ? drill : x))
        : [drill, ...others];
      return { ...s, drills };
    });
    localStorage.setItem(LS_KEYS.subjects, JSON.stringify(next));
    return;
  }

  await setDoc(doc(db, 'subjects', subjectId, 'drills', drill.id), {
    day: drill.day,
    date: (drill.date || '').slice(0, 40),
    title: drill.title,
    intro: drill.intro,
    focusItems: drill.focusItems,
    tableExercises: drill.tableExercises.map((te) => ({
      id: te.id,
      title: te.title,
      headers: te.headers,
      rows: serializeRows(te.rows),
      ...(te.cellOptions ? { cellOptions: te.cellOptions } : {}),
    })),
    vfBlocks: drill.vfBlocks,
    checklist: drill.checklist,
    gabarito: drill.gabarito,
    isCurrent: drill.isCurrent,
    updatedAt: nowIso(),
  });
}

// ===============================================================
// User Progress (Answers, Drill Attempts, Chat History)
// ===============================================================

export async function loadUserAnswers(
  uid?: string
): Promise<Record<string, QuestionAnswer>> {
  if (!isFirebaseConfigured || !db || !uid) {
    try {
      return JSON.parse(localStorage.getItem(LS_KEYS.answers) || '{}');
    } catch {
      return {};
    }
  }

  const snap = await getDocs(collection(db, 'userProgress', uid, 'questionAnswers'));
  const res: Record<string, QuestionAnswer> = {};
  for (const d of snap.docs) {
    res[d.id] = d.data() as QuestionAnswer;
  }
  return res;
}

export async function saveQuestionAnswer(
  questionId: string,
  answer: QuestionAnswer,
  uid?: string
): Promise<void> {
  if (!isFirebaseConfigured || !db || !uid) {
    const current = await loadUserAnswers();
    current[questionId] = answer;
    localStorage.setItem(LS_KEYS.answers, JSON.stringify(current));
    return;
  }

  await setDoc(doc(db, 'userProgress', uid, 'questionAnswers', questionId), {
    selected: answer.selected ?? '',
    eliminated: answer.eliminated ?? [],
    isCorrect: Boolean(answer.isCorrect),
    attempts: answer.attempts ?? 1,
    lastAnsweredAt: answer.lastAnsweredAt || nowIso(),
    inErrorBook: Boolean(answer.inErrorBook),
  });
}

export async function loadDrillAttempts(
  uid?: string
): Promise<Record<string, DrillAttempt>> {
  if (!isFirebaseConfigured || !db || !uid) {
    try {
      return JSON.parse(localStorage.getItem(LS_KEYS.drills) || '{}');
    } catch {
      return {};
    }
  }

  const snap = await getDocs(collection(db, 'userProgress', uid, 'drillAttempts'));
  const res: Record<string, DrillAttempt> = {};
  for (const d of snap.docs) {
    res[d.id] = d.data() as DrillAttempt;
  }
  return res;
}

export async function saveDrillAttempt(
  drillId: string,
  attempt: DrillAttempt,
  uid?: string
): Promise<void> {
  if (!isFirebaseConfigured || !db || !uid) {
    const current = await loadDrillAttempts();
    current[drillId] = attempt;
    localStorage.setItem(LS_KEYS.drills, JSON.stringify(current));
    return;
  }

  await setDoc(doc(db, 'userProgress', uid, 'drillAttempts', drillId), {
    tableAnswers: attempt.tableAnswers,
    vfAnswers: attempt.vfAnswers,
    checklistDone: attempt.checklistDone,
    score: attempt.score,
    total: attempt.total,
    completedAt: attempt.completedAt || nowIso(),
    wrongItems: attempt.wrongItems,
  });
}

export async function loadChatSession(
  subjectId: string,
  uid?: string
): Promise<ChatMessage[]> {
  if (!isFirebaseConfigured || !db || !uid) {
    try {
      const all = JSON.parse(localStorage.getItem(LS_KEYS.chats) || '{}');
      return all[subjectId] || [];
    } catch {
      return [];
    }
  }

  const snap = await getDocs(collection(db, 'userProgress', uid, 'chatSessions'));
  const found = snap.docs.find((d) => d.id === subjectId);
  if (!found) return [];
  return (found.data().messages as ChatMessage[]) || [];
}

export async function saveChatSession(
  subjectId: string,
  messages: ChatMessage[],
  uid?: string
): Promise<void> {
  const trimmed = messages.slice(-60).map((m) => ({
    id: m.id,
    role: m.role,
    text: m.text,
    toolActions: m.toolActions || [],
    createdAt: m.createdAt,
  }));

  if (!isFirebaseConfigured || !db || !uid) {
    const all = JSON.parse(localStorage.getItem(LS_KEYS.chats) || '{}');
    all[subjectId] = trimmed;
    localStorage.setItem(LS_KEYS.chats, JSON.stringify(all));
    return;
  }

  await setDoc(doc(db, 'userProgress', uid, 'chatSessions', subjectId), {
    messages: trimmed,
    updatedAt: nowIso(),
  });
}

// ===============================================================
// Daily Study Plan & Spaced Review Queue
// ===============================================================

export async function loadDailyPlan(
  dateKey: string,
  uid?: string
): Promise<DailyPlan | null> {
  if (!isFirebaseConfigured || !db || !uid) {
    try {
      const all = JSON.parse(localStorage.getItem(LS_KEYS.dailyPlans) || '{}') as Record<
        string,
        DailyPlan
      >;
      return all[dateKey] || null;
    } catch {
      return null;
    }
  }

  const snap = await getDoc(doc(db, 'userProgress', uid, 'dailyPlans', dateKey));
  if (!snap.exists()) return null;
  const data = snap.data();
  return {
    date: String(data.date ?? dateKey),
    dailyLimit: typeof data.dailyLimit === 'number' ? data.dailyLimit : 2,
    selectedSubjectIds: Array.isArray(data.selectedSubjectIds)
      ? data.selectedSubjectIds.map(String)
      : [],
    progress: (data.progress as DailyPlan['progress']) ?? {},
    overrideSundayRest: Boolean(data.overrideSundayRest),
    updatedAt: data.updatedAt ? String(data.updatedAt) : undefined,
  };
}

export async function saveDailyPlan(plan: DailyPlan, uid?: string): Promise<void> {
  const payload: DailyPlan = {
    date: plan.date,
    dailyLimit: Math.max(1, Math.min(10, plan.dailyLimit || 2)),
    selectedSubjectIds: plan.selectedSubjectIds.slice(0, 10),
    progress: plan.progress || {},
    overrideSundayRest: Boolean(plan.overrideSundayRest),
    updatedAt: nowIso(),
  };

  if (!isFirebaseConfigured || !db || !uid) {
    let all: Record<string, DailyPlan> = {};
    try {
      all = JSON.parse(localStorage.getItem(LS_KEYS.dailyPlans) || '{}');
    } catch {
      all = {};
    }
    all[plan.date] = payload;
    localStorage.setItem(LS_KEYS.dailyPlans, JSON.stringify(all));
    return;
  }

  await setDoc(doc(db, 'userProgress', uid, 'dailyPlans', plan.date), payload);
}

export async function loadReviewQueue(
  uid?: string
): Promise<Record<string, SubjectReviewState>> {
  if (!isFirebaseConfigured || !db || !uid) {
    try {
      return JSON.parse(localStorage.getItem(LS_KEYS.reviewQueue) || '{}');
    } catch {
      return {};
    }
  }

  const snap = await getDocs(collection(db, 'userProgress', uid, 'reviewQueue'));
  const res: Record<string, SubjectReviewState> = {};
  for (const d of snap.docs) {
    const data = d.data();
    res[d.id] = {
      subjectId: String(data.subjectId ?? d.id),
      reviewCount: typeof data.reviewCount === 'number' ? data.reviewCount : 0,
      lastReviewedDate: data.lastReviewedDate ? String(data.lastReviewedDate) : undefined,
      nextReviewDate: data.nextReviewDate ? String(data.nextReviewDate) : undefined,
      intervalDays: typeof data.intervalDays === 'number' ? data.intervalDays : undefined,
      updatedAt: data.updatedAt ? String(data.updatedAt) : undefined,
    };
  }
  return res;
}

export async function saveSubjectReviewState(
  state: SubjectReviewState,
  uid?: string
): Promise<void> {
  const payload: Record<string, unknown> = {
    subjectId: state.subjectId,
    reviewCount: Math.max(0, state.reviewCount),
    updatedAt: nowIso(),
  };
  if (state.lastReviewedDate) payload.lastReviewedDate = state.lastReviewedDate;
  if (state.nextReviewDate) payload.nextReviewDate = state.nextReviewDate;
  if (typeof state.intervalDays === 'number') payload.intervalDays = state.intervalDays;

  if (!isFirebaseConfigured || !db || !uid) {
    let all: Record<string, SubjectReviewState> = {};
    try {
      all = JSON.parse(localStorage.getItem(LS_KEYS.reviewQueue) || '{}');
    } catch {
      all = {};
    }
    all[state.subjectId] = {
      ...state,
      updatedAt: String(payload.updatedAt),
    };
    localStorage.setItem(LS_KEYS.reviewQueue, JSON.stringify(all));
    return;
  }

  await setDoc(doc(db, 'userProgress', uid, 'reviewQueue', state.subjectId), payload);
}

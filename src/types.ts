export interface QuestionOption {
  key: string;
  text: string;
}

export interface Question {
  id: string;
  code: string;
  day: number;
  topicCode: string;
  type: 'ce' | 'mc';
  prompt: string;
  baseText?: string;
  options: QuestionOption[];
  answer: string;
  explanation: string;
  board: string;
  organ?: string;
  role?: string;
  year?: string | number;
  confidence: string;
  examUrl?: string;
  lawWarning?: boolean | string;
  archived?: boolean;
}

export interface SummarySection {
  id: string;
  order: number;
  title: string;
  markdown: string;
  lessonMarkdown?: string;
  audioPath?: string;
}

export interface FocusItem {
  rule: string;
  example: string;
}

export interface TableExercise {
  id: string;
  title: string;
  headers: string[];
  rows: string[][];
  /** Optional per-cell dropdown options keyed by "${rowIdx}-${colIdx}" */
  cellOptions?: Record<string, string[]>;
}

export interface VfItem {
  key: string;
  statement: string;
  isTrue: boolean;
  explanation: string;
}

export interface VfBlock {
  id: string;
  secNum: string;
  title: string;
  items: VfItem[];
}

export interface Drill {
  id: string;
  day: number;
  date: string;
  title: string;
  intro: string;
  isCurrent: boolean;
  focusItems: FocusItem[];
  tableExercises: TableExercise[];
  vfBlocks: VfBlock[];
  checklist: string[];
  gabarito: Record<string, { prompt: string; answer: string }>;
}

export interface MemoryTable {
  id: string;
  order: number;
  title: string;
  description: string;
  headers: string[];
  rows: string[][];
  /** Optional per-cell dropdown options keyed by "${rowIdx}-${colIdx}" */
  cellOptions?: Record<string, string[]>;
}

export interface Subject {
  id: string;
  slug: string;
  name: string;
  shortName: string;
  icon: string;
  color: string;
  order: number;
  envios: string[];
  topicCodes: Record<string, string>;
  summarySections: SummarySection[];
  questions: Question[];
  drills: Drill[];
  memoryTables: MemoryTable[];
}

export interface QuestionAnswer {
  selected?: string;
  eliminated: string[];
  isCorrect?: boolean;
  attempts: number;
  lastAnsweredAt: string;
  inErrorBook: boolean;
}

export interface DrillAttempt {
  tableAnswers: Record<string, string>;
  vfAnswers: Record<string, 'V' | 'F' | 'NS'>;
  checklistDone: string[];
  score: number;
  total: number;
  completedAt: string;
  wrongItems: string[];
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'model';
  text: string;
  imagePreview?: string;
  toolActions?: string[];
  createdAt: string;
}

export interface DailySubjectProgress {
  summaryDone: boolean;
  memoryDone: boolean;
  questionsDone: boolean;
  sentToReview: boolean;
  sentAt?: string;
}

export interface DailyPlan {
  date: string; // YYYY-MM-DD (local)
  dailyLimit: number; // default: 2
  selectedSubjectIds: string[];
  progress: Record<string, DailySubjectProgress>;
  overrideSundayRest?: boolean;
  updatedAt?: string;
}

export interface SubjectReviewState {
  subjectId: string;
  reviewCount: number;
  lastReviewedDate?: string; // YYYY-MM-DD
  nextReviewDate?: string; // YYYY-MM-DD
  intervalDays?: number;
  updatedAt?: string;
}

export type ActiveTab = 'resumo' | 'memorizacao' | 'questoes' | 'tutor';

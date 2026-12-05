import type { DailyPlan, Subject, SubjectReviewState } from '../types';

/**
 * Retorna a data local no formato YYYY-MM-DD (evitando bugs de fuso UTC).
 */
export function toLocalDateKey(date: Date = new Date()): string {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

export function parseLocalDateKey(dateKey: string): Date {
  const [y, m, d] = dateKey.split('-').map(Number);
  return new Date(y, (m || 1) - 1, d || 1, 12, 0, 0);
}

export function isSunday(date: Date = new Date()): boolean {
  return date.getDay() === 0;
}

export function formatShortBrDate(dateKey?: string): string {
  if (!dateKey) return '—';
  const parts = dateKey.split('-');
  if (parts.length !== 3) return dateKey;
  return `${parts[2]}/${parts[1]}`;
}

export function formatWeekdayLabel(date: Date = new Date()): string {
  const names = [
    'Domingo',
    'Segunda-feira',
    'Terça-feira',
    'Quarta-feira',
    'Quinta-feira',
    'Sexta-feira',
    'Sábado',
  ];
  return names[date.getDay()] ?? '';
}

/**
 * Progressão espaçada de revisão quando o usuário conclui o ciclo completo da matéria
 * (Caderno + Memorização + Questões) e clica em "Mandar para revisão".
 */
export function nextIntervalForCount(nextReviewCount: number): number {
  if (nextReviewCount <= 1) return 2;
  if (nextReviewCount === 2) return 4;
  if (nextReviewCount === 3) return 7;
  return 14;
}

/**
 * Soma `days` à data informada e, se cair no domingo (dia de descanso),
 * empurra automaticamente para segunda-feira.
 */
export function addDaysSkippingSunday(baseDateKey: string, days: number): string {
  const dt = parseLocalDateKey(baseDateKey);
  dt.setDate(dt.getDate() + days);
  if (dt.getDay() === 0) {
    dt.setDate(dt.getDate() + 1);
  }
  return toLocalDateKey(dt);
}

/**
 * Verifica se um timestamp ISO pertence ao dia local `dateKey` (YYYY-MM-DD).
 */
export function isIsoOnLocalDate(iso: string | undefined, dateKey: string): boolean {
  if (!iso) return false;
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return false;
  return toLocalDateKey(parsed) === dateKey;
}

/**
 * Cria um plano diário vazio para o dia informado, preservando o limite padrão (2 matérias/dia).
 */
export function createEmptyDailyPlan(dateKey: string, dailyLimit = 2): DailyPlan {
  return {
    date: dateKey,
    dailyLimit,
    selectedSubjectIds: [],
    progress: {},
    overrideSundayRest: false,
    updatedAt: new Date().toISOString(),
  };
}

/**
 * Ordena matérias por prioridade de revisão hoje:
 * 1) Atrasadas / vencendo hoje (nextReviewDate <= hoje)
 * 2) Nunca enviadas para revisão ainda
 * 3) Revisadas há mais tempo (menor nextReviewDate)
 */
export function rankSubjectsForToday(
  subjects: Subject[],
  reviewQueue: Record<string, SubjectReviewState>,
  todayKey: string
): Subject[] {
  return [...subjects].sort((a, b) => {
    const ra = reviewQueue[a.id];
    const rb = reviewQueue[b.id];

    const score = (r?: SubjectReviewState) => {
      if (!r || !r.nextReviewDate) return 1; // Nunca revisada -> prioridade alta
      if (r.nextReviewDate <= todayKey) return 0; // Revisão vencida / para hoje -> prioridade máxima
      return 2; // Agendada para o futuro
    };

    const sa = score(ra);
    const sb = score(rb);
    if (sa !== sb) return sa - sb;

    if (ra?.nextReviewDate && rb?.nextReviewDate && ra.nextReviewDate !== rb.nextReviewDate) {
      return ra.nextReviewDate.localeCompare(rb.nextReviewDate);
    }
    return a.order - b.order;
  });
}

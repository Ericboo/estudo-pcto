import React, { useMemo } from 'react';
import {
  CalendarCheck2,
  BookMarked,
  Brain,
  ListChecks,
  CheckCircle2,
  Circle,
  Send,
  Sparkles,
  Sun,
  RotateCcw,
  ArrowUpRight,
  Minus,
  Plus,
  Clock,
} from 'lucide-react';
import type {
  ActiveTab,
  DailyPlan,
  DailySubjectProgress,
  DrillAttempt,
  QuestionAnswer,
  Subject,
  SubjectReviewState,
} from '../types';
import {
  formatShortBrDate,
  formatWeekdayLabel,
  isIsoOnLocalDate,
  isSunday,
  rankSubjectsForToday,
} from '../lib/reviewSchedule';

interface DailyReviewSectionProps {
  todayKey: string;
  subjects: Subject[];
  dailyPlan: DailyPlan;
  reviewQueue: Record<string, SubjectReviewState>;
  answers: Record<string, QuestionAnswer>;
  drillAttempts: Record<string, DrillAttempt>;
  onUpdatePlan: (next: DailyPlan) => Promise<void>;
  onSendToReview: (subjectId: string) => Promise<void>;
  onReopenReviewToday: (subjectId: string) => Promise<void>;
  onOpenSubject: (subjectId: string, tab?: ActiveTab) => void;
}

const WEEKDAYS = [
  { idx: 1, label: 'Seg' },
  { idx: 2, label: 'Ter' },
  { idx: 3, label: 'Qua' },
  { idx: 4, label: 'Qui' },
  { idx: 5, label: 'Sex' },
  { idx: 6, label: 'Sáb' },
  { idx: 0, label: 'Dom' },
];

const EMPTY_PROGRESS: DailySubjectProgress = {
  summaryDone: false,
  memoryDone: false,
  questionsDone: false,
  sentToReview: false,
};

export const DailyReviewSection: React.FC<DailyReviewSectionProps> = ({
  todayKey,
  subjects,
  dailyPlan,
  reviewQueue,
  answers,
  drillAttempts,
  onUpdatePlan,
  onSendToReview,
  onReopenReviewToday,
  onOpenSubject,
}) => {
  const now = new Date();
  const todayDow = now.getDay();
  const sundayToday = isSunday(now);
  const showSundayRest = sundayToday && !dailyPlan.overrideSundayRest;

  const subjectMap = useMemo(() => {
    const map = new Map<string, Subject>();
    for (const s of subjects) map.set(s.id, s);
    return map;
  }, [subjects]);

  const rankedSubjects = useMemo(
    () => rankSubjectsForToday(subjects, reviewQueue, todayKey),
    [subjects, reviewQueue, todayKey]
  );

  // Filtra apenas IDs que ainda existem nas matérias atuais
  const selectedIds = useMemo(
    () => dailyPlan.selectedSubjectIds.filter((id) => subjectMap.has(id)),
    [dailyPlan.selectedSubjectIds, subjectMap]
  );

  // Detecta atividade real feita hoje (questões respondidas hoje e treinos concluídos hoje)
  const activityTodayBySubject = useMemo(() => {
    const res: Record<string, { questionsToday: number; drillsToday: number }> = {};
    for (const s of subjects) {
      let questionsToday = 0;
      for (const q of s.questions) {
        if (isIsoOnLocalDate(answers[q.id]?.lastAnsweredAt, todayKey)) {
          questionsToday += 1;
        }
      }
      let drillsToday = 0;
      for (const d of s.drills) {
        if (isIsoOnLocalDate(drillAttempts[d.id]?.completedAt, todayKey)) {
          drillsToday += 1;
        }
      }
      res[s.id] = { questionsToday, drillsToday };
    }
    return res;
  }, [subjects, answers, drillAttempts, todayKey]);

  const handleToggleSubject = async (subjectId: string) => {
    const isSelected = selectedIds.includes(subjectId);
    if (isSelected) {
      const nextIds = selectedIds.filter((id) => id !== subjectId);
      await onUpdatePlan({ ...dailyPlan, selectedSubjectIds: nextIds });
      return;
    }
    if (selectedIds.length >= dailyPlan.dailyLimit) {
      return;
    }
    await onUpdatePlan({
      ...dailyPlan,
      selectedSubjectIds: [...selectedIds, subjectId],
    });
  };

  const handleAutoSuggest = async () => {
    const suggested = rankedSubjects
      .slice(0, dailyPlan.dailyLimit)
      .map((s) => s.id);
    await onUpdatePlan({
      ...dailyPlan,
      selectedSubjectIds: suggested,
    });
  };

  const handleChangeLimit = async (delta: number) => {
    const nextLimit = Math.max(1, Math.min(6, dailyPlan.dailyLimit + delta));
    if (nextLimit === dailyPlan.dailyLimit) return;
    await onUpdatePlan({
      ...dailyPlan,
      dailyLimit: nextLimit,
      selectedSubjectIds: selectedIds.slice(0, nextLimit),
    });
  };

  const handleToggleStep = async (
    subjectId: string,
    field: 'summaryDone' | 'memoryDone' | 'questionsDone'
  ) => {
    const cur = dailyPlan.progress[subjectId] || EMPTY_PROGRESS;
    const nextProgress: DailySubjectProgress = {
      ...cur,
      [field]: !cur[field],
    };
    await onUpdatePlan({
      ...dailyPlan,
      progress: {
        ...dailyPlan.progress,
        [subjectId]: nextProgress,
      },
    });
  };

  const getReviewBadge = (subjectId: string) => {
    const r = reviewQueue[subjectId];
    if (!r || !r.nextReviewDate) {
      return {
        text: 'Nova na fila',
        cls: 'border-sky-500/30 bg-sky-500/10 text-sky-300',
      };
    }
    if (r.lastReviewedDate === todayKey) {
      return {
        text: `Revisada hoje · próx. ${formatShortBrDate(r.nextReviewDate)}`,
        cls: 'border-emerald-500/30 bg-emerald-500/15 text-emerald-300',
      };
    }
    if (r.nextReviewDate <= todayKey) {
      return {
        text:
          r.nextReviewDate === todayKey
            ? 'Vence hoje'
            : `Atrasada (${formatShortBrDate(r.nextReviewDate)})`,
        cls: 'border-amber-500/40 bg-amber-500/15 text-amber-300',
      };
    }
    return {
      text: `Próx. ${formatShortBrDate(r.nextReviewDate)}`,
      cls: 'border-slate-700 bg-slate-900 text-slate-400',
    };
  };

  const completedTodayCount = selectedIds.filter(
    (id) => dailyPlan.progress[id]?.sentToReview
  ).length;

  return (
    <section className="rounded-3xl border border-slate-800 bg-slate-900/75 p-5 sm:p-6 space-y-5">
      {/* Header + Week Strip */}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-300">
            <CalendarCheck2 className="h-3.5 w-3.5" />
            Rotina de Hoje · {formatWeekdayLabel(now)}, {formatShortBrDate(todayKey)}
          </div>
          <h2 className="mt-2 text-lg sm:text-xl font-bold text-white">
            Revisão do Dia
          </h2>
          <p className="text-xs text-slate-400">
            Escolha {dailyPlan.dailyLimit} {dailyPlan.dailyLimit === 1 ? 'matéria' : 'matérias'} hoje, conclua Caderno + Memorização + Questões e mande para revisão. Domingo é descanso.
          </p>
        </div>

        {/* Daily Limit Control */}
        <div className="flex items-center gap-2">
          <div className="flex items-center gap-1 rounded-xl border border-slate-800 bg-slate-950 px-2.5 py-1.5 text-xs text-slate-300">
            <span className="text-slate-400 mr-1">Meta/dia:</span>
            <button
              type="button"
              onClick={() => handleChangeLimit(-1)}
              disabled={dailyPlan.dailyLimit <= 1}
              aria-label="Diminuir limite diário"
              className="rounded-md p-0.5 text-slate-400 hover:bg-slate-800 hover:text-white disabled:opacity-30"
            >
              <Minus className="h-3.5 w-3.5" />
            </button>
            <span className="w-5 text-center font-bold text-amber-300">
              {dailyPlan.dailyLimit}
            </span>
            <button
              type="button"
              onClick={() => handleChangeLimit(1)}
              disabled={dailyPlan.dailyLimit >= 6}
              aria-label="Aumentar limite diário"
              className="rounded-md p-0.5 text-slate-400 hover:bg-slate-800 hover:text-white disabled:opacity-30"
            >
              <Plus className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Week Schedule Pill Strip */}
      <div className="grid grid-cols-7 gap-1.5">
        {WEEKDAYS.map((d) => {
          const isToday = d.idx === todayDow;
          const isRest = d.idx === 0;
          return (
            <div
              key={d.idx}
              className={`rounded-xl border px-2 py-1.5 text-center text-[11px] font-semibold transition ${
                isToday
                  ? isRest
                    ? 'border-sky-400/60 bg-sky-500/20 text-sky-200'
                    : 'border-amber-400/60 bg-amber-500/20 text-amber-200'
                  : isRest
                    ? 'border-slate-800/80 bg-slate-950/60 text-slate-500'
                    : 'border-slate-800/80 bg-slate-950/70 text-slate-400'
              }`}
            >
              <div>{d.label}</div>
              <div className="mt-0.5 text-[10px] font-normal opacity-80">
                {isRest ? 'OFF' : `${dailyPlan.dailyLimit} mat.`}
              </div>
            </div>
          );
        })}
      </div>

      {/* Sunday Rest Mode */}
      {showSundayRest ? (
        <div className="rounded-2xl border border-sky-500/30 bg-gradient-to-br from-sky-950/40 via-slate-950/80 to-slate-950 p-5 text-center space-y-3">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl border border-sky-400/30 bg-sky-500/15 text-sky-300">
            <Sun className="h-6 w-6" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white">
              Domingo é dia de descanso!
            </h3>
            <p className="mt-1 text-xs sm:text-sm text-slate-300 max-w-md mx-auto">
              Descansar faz parte da aprovação (e mantém o pique pro TAF e pra semana de aulas). Todas as revisões agendadas pulam automaticamente o domingo para segunda-feira.
            </p>
          </div>
          <button
            type="button"
            onClick={() =>
              onUpdatePlan({ ...dailyPlan, overrideSundayRest: true })
            }
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2 text-xs font-semibold text-slate-300 hover:border-amber-400/50 hover:text-amber-200"
          >
            Quero abrir exceção e estudar hoje
          </button>
        </div>
      ) : (
        <>
          {sundayToday && dailyPlan.overrideSundayRest && (
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-sky-500/30 bg-sky-500/10 px-3.5 py-2 text-xs text-sky-200">
              <span>Modo exceção de domingo ativado.</span>
              <button
                type="button"
                onClick={() =>
                  onUpdatePlan({ ...dailyPlan, overrideSundayRest: false })
                }
                className="font-semibold underline hover:text-white"
              >
                Voltar ao descanso
              </button>
            </div>
          )}

          {/* Subject Selector */}
          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="text-xs font-semibold text-slate-300">
                Matérias escolhidas para hoje:{' '}
                <span className="text-amber-300">
                  {selectedIds.length}/{dailyPlan.dailyLimit}
                </span>
                {selectedIds.length > 0 && (
                  <span className="ml-2 text-emerald-300">
                    ({completedTodayCount}/{selectedIds.length} enviadas p/ revisão)
                  </span>
                )}
              </div>
              <button
                type="button"
                onClick={handleAutoSuggest}
                className="inline-flex items-center gap-1.5 rounded-xl border border-amber-500/40 bg-amber-500/10 px-3 py-1.5 text-xs font-semibold text-amber-300 hover:bg-amber-500/20"
              >
                <Sparkles className="h-3.5 w-3.5" />
                Sugerir {dailyPlan.dailyLimit} de hoje
              </button>
            </div>

            <div className="flex flex-wrap gap-2">
              {rankedSubjects.map((s) => {
                const isSelected = selectedIds.includes(s.id);
                const disabled =
                  !isSelected && selectedIds.length >= dailyPlan.dailyLimit;
                const badge = getReviewBadge(s.id);
                const sentToday = Boolean(dailyPlan.progress[s.id]?.sentToReview);

                return (
                  <button
                    key={s.id}
                    type="button"
                    disabled={disabled}
                    onClick={() => handleToggleSubject(s.id)}
                    className={`group flex items-center gap-2 rounded-2xl border px-3 py-2 text-left text-xs transition ${
                      isSelected
                        ? sentToday
                          ? 'border-emerald-500/60 bg-emerald-500/15 text-emerald-100'
                          : 'border-amber-400/70 bg-amber-500/15 text-amber-100'
                        : 'border-slate-800 bg-slate-950/70 text-slate-300 hover:border-slate-600'
                    } disabled:cursor-not-allowed disabled:opacity-40`}
                  >
                    {isSelected ? (
                      <CheckCircle2
                        className={`h-4 w-4 shrink-0 ${
                          sentToday ? 'text-emerald-400' : 'text-amber-400'
                        }`}
                      />
                    ) : (
                      <Circle className="h-4 w-4 shrink-0 text-slate-600 group-hover:text-slate-400" />
                    )}
                    <span className="font-semibold">{s.shortName || s.name}</span>
                    <span
                      className={`rounded-md border px-1.5 py-0.5 text-[10px] font-medium ${badge.cls}`}
                    >
                      {badge.text}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Active Today Cards */}
          {selectedIds.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-950/40 p-5 text-center text-xs text-slate-400">
              Clique em até <strong className="text-white">{dailyPlan.dailyLimit} matérias</strong> acima (ou em{' '}
              <strong className="text-amber-300">Sugerir {dailyPlan.dailyLimit} de hoje</strong>) para montar seu checklist completo do dia.
            </div>
          ) : (
            <div className="grid gap-3.5 md:grid-cols-2">
              {selectedIds.map((subjectId) => {
                const s = subjectMap.get(subjectId);
                if (!s) return null;
                const prog = dailyPlan.progress[subjectId] || EMPTY_PROGRESS;
                const activity = activityTodayBySubject[subjectId] || {
                  questionsToday: 0,
                  drillsToday: 0,
                };
                const revState = reviewQueue[subjectId];

                const summaryDone = prog.summaryDone;
                const memoryDone = prog.memoryDone || activity.drillsToday > 0;
                const questionsDone =
                  prog.questionsDone || activity.questionsToday > 0;
                const doneSteps =
                  (summaryDone ? 1 : 0) +
                  (memoryDone ? 1 : 0) +
                  (questionsDone ? 1 : 0);
                const allDone = doneSteps === 3;

                return (
                  <div
                    key={subjectId}
                    className={`flex flex-col justify-between rounded-2xl border p-4 transition ${
                      prog.sentToReview
                        ? 'border-emerald-500/50 bg-emerald-950/20'
                        : 'border-slate-800 bg-slate-950/75'
                    }`}
                  >
                    <div>
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <h3 className="text-sm sm:text-base font-bold text-white">
                            {s.name}
                          </h3>
                          <p className="text-[11px] text-slate-400">
                            {prog.sentToReview
                              ? `Enviada p/ revisão · próx. em ${formatShortBrDate(revState?.nextReviewDate)}`
                              : `${doneSteps}/3 etapas concluídas hoje`}
                          </p>
                        </div>

                        {prog.sentToReview ? (
                          <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/40 bg-emerald-500/15 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-300">
                            <CheckCircle2 className="h-3.5 w-3.5" />
                            Em revisão
                          </span>
                        ) : (
                          <span className="rounded-full border border-slate-700 bg-slate-900 px-2.5 py-0.5 text-[11px] font-semibold text-slate-300">
                            {Math.round((doneSteps / 3) * 100)}%
                          </span>
                        )}
                      </div>

                      {/* 3 Mandatory Steps */}
                      <div className="mt-3.5 space-y-2">
                        {/* Step 1: Caderno */}
                        <div className="flex items-center justify-between gap-2 rounded-xl border border-slate-800/90 bg-slate-900/70 px-3 py-2">
                          <button
                            type="button"
                            onClick={() => handleToggleStep(subjectId, 'summaryDone')}
                            className="flex items-center gap-2.5 text-left text-xs font-medium text-slate-200 hover:text-white"
                          >
                            {summaryDone ? (
                              <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                            ) : (
                              <Circle className="h-4 w-4 shrink-0 text-slate-500" />
                            )}
                            <BookMarked className="h-3.5 w-3.5 shrink-0 text-amber-400" />
                            <span className={summaryDone ? 'line-through text-slate-400' : ''}>
                              Ler o caderno ({s.summarySections.length} tópicos)
                            </span>
                          </button>
                          <button
                            type="button"
                            onClick={() => onOpenSubject(subjectId, 'resumo')}
                            className="inline-flex items-center gap-0.5 rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-[11px] font-semibold text-amber-300 hover:border-amber-400/60"
                          >
                            Abrir
                            <ArrowUpRight className="h-3 w-3" />
                          </button>
                        </div>

                        {/* Step 2: Memorização */}
                        <div className="flex items-center justify-between gap-2 rounded-xl border border-slate-800/90 bg-slate-900/70 px-3 py-2">
                          <button
                            type="button"
                            onClick={() => handleToggleStep(subjectId, 'memoryDone')}
                            className="flex items-center gap-2.5 text-left text-xs font-medium text-slate-200 hover:text-white"
                          >
                            {memoryDone ? (
                              <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                            ) : (
                              <Circle className="h-4 w-4 shrink-0 text-slate-500" />
                            )}
                            <Brain className="h-3.5 w-3.5 shrink-0 text-violet-400" />
                            <span className={memoryDone ? 'line-through text-slate-400' : ''}>
                              Memorização
                              {activity.drillsToday > 0 && (
                                <span className="ml-1.5 text-[10px] text-emerald-300 no-underline">
                                  ({activity.drillsToday} treino hoje)
                                </span>
                              )}
                            </span>
                          </button>
                          <button
                            type="button"
                            onClick={() => onOpenSubject(subjectId, 'memorizacao')}
                            className="inline-flex items-center gap-0.5 rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-[11px] font-semibold text-violet-300 hover:border-violet-400/60"
                          >
                            Treinar
                            <ArrowUpRight className="h-3 w-3" />
                          </button>
                        </div>

                        {/* Step 3: Questões */}
                        <div className="flex items-center justify-between gap-2 rounded-xl border border-slate-800/90 bg-slate-900/70 px-3 py-2">
                          <button
                            type="button"
                            onClick={() => handleToggleStep(subjectId, 'questionsDone')}
                            className="flex items-center gap-2.5 text-left text-xs font-medium text-slate-200 hover:text-white"
                          >
                            {questionsDone ? (
                              <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                            ) : (
                              <Circle className="h-4 w-4 shrink-0 text-slate-500" />
                            )}
                            <ListChecks className="h-3.5 w-3.5 shrink-0 text-sky-400" />
                            <span className={questionsDone ? 'line-through text-slate-400' : ''}>
                              Questões
                              {activity.questionsToday > 0 && (
                                <span className="ml-1.5 text-[10px] text-emerald-300 no-underline">
                                  ({activity.questionsToday} hoje)
                                </span>
                              )}
                            </span>
                          </button>
                          <button
                            type="button"
                            onClick={() => onOpenSubject(subjectId, 'questoes')}
                            className="inline-flex items-center gap-0.5 rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-[11px] font-semibold text-sky-300 hover:border-sky-400/60"
                          >
                            Resolver
                            <ArrowUpRight className="h-3 w-3" />
                          </button>
                        </div>
                      </div>
                    </div>

                    {/* Send to Review Footer Action */}
                    <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between gap-2">
                      {prog.sentToReview ? (
                        <>
                          <div className="flex items-center gap-1.5 text-[11px] text-emerald-300">
                            <Clock className="h-3.5 w-3.5" />
                            <span>
                              Ciclo #{revState?.reviewCount || 1} · Próx. revisão:{' '}
                              <strong>{formatShortBrDate(revState?.nextReviewDate)}</strong>
                            </span>
                          </div>
                          <button
                            type="button"
                            onClick={() => onReopenReviewToday(subjectId)}
                            className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-[11px] font-semibold text-slate-300 hover:text-white"
                          >
                            <RotateCcw className="h-3 w-3" />
                            Reabrir
                          </button>
                        </>
                      ) : (
                        <button
                          type="button"
                          onClick={() => onSendToReview(subjectId)}
                          className={`flex w-full items-center justify-center gap-1.5 rounded-xl py-2.5 text-xs font-bold transition ${
                            allDone
                              ? 'bg-emerald-500 text-slate-950 hover:bg-emerald-400 shadow-lg shadow-emerald-500/20'
                              : 'border border-emerald-500/40 bg-emerald-500/10 text-emerald-300 hover:bg-emerald-500/20'
                          }`}
                        >
                          <Send className="h-3.5 w-3.5" />
                          {allDone
                            ? 'Mandar para revisão'
                            : `Mandar para revisão (${doneSteps}/3 feitas)`}
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </>
      )}

      {/* Compact Spaced Review Queue Overview */}
      {Object.keys(reviewQueue).length > 0 && (
        <div className="rounded-2xl border border-slate-800/80 bg-slate-950/60 px-3.5 py-2.5">
          <div className="flex flex-wrap items-center gap-2 text-[11px]">
            <span className="font-semibold text-slate-400">Fila de revisão:</span>
            {subjects.map((s) => {
              const r = reviewQueue[s.id];
              if (!r) return null;
              return (
                <span
                  key={s.id}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-800 bg-slate-900 px-2 py-0.5 text-slate-300"
                >
                  <strong className="text-white">{s.shortName || s.name}</strong>
                  <span className="text-slate-500">·</span>
                  <span>{r.reviewCount}×</span>
                  {r.nextReviewDate && (
                    <>
                      <span className="text-slate-500">·</span>
                      <span
                        className={
                          r.nextReviewDate <= todayKey
                            ? 'text-amber-300 font-semibold'
                            : 'text-emerald-300'
                        }
                      >
                        próx. {formatShortBrDate(r.nextReviewDate)}
                      </span>
                    </>
                  )}
                </span>
              );
            })}
          </div>
        </div>
      )}
    </section>
  );
};

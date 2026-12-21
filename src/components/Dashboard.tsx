import React, { useState } from 'react';
import {
  Scale,
  BookOpen,
  Network,
  Plus,
  AlertOctagon,
  CheckCircle2,
  Brain,
  BookMarked,
  ArrowRight,
  Target,
  Trash2,
} from 'lucide-react';
import { DailyReviewSection } from './DailyReviewSection';
import type {
  ActiveTab,
  DailyPlan,
  DrillAttempt,
  QuestionAnswer,
  Subject,
  SubjectReviewState,
} from '../types';

interface DashboardProps {
  todayKey: string;
  subjects: Subject[];
  answers: Record<string, QuestionAnswer>;
  drillAttempts: Record<string, DrillAttempt>;
  dailyPlan: DailyPlan;
  reviewQueue: Record<string, SubjectReviewState>;
  onUpdateDailyPlan: (next: DailyPlan) => Promise<void>;
  onSendToReview: (subjectId: string) => Promise<void>;
  onReopenReviewToday: (subjectId: string) => Promise<void>;
  onOpenSubject: (subjectId: string, tab?: ActiveTab, onlyErrors?: boolean) => void;
  onAddSubject: (name: string, shortName: string) => Promise<void>;
  onDeleteSubject: (subjectId: string) => Promise<void>;
}

export const Dashboard: React.FC<DashboardProps> = ({
  todayKey,
  subjects,
  answers,
  drillAttempts,
  dailyPlan,
  reviewQueue,
  onUpdateDailyPlan,
  onSendToReview,
  onReopenReviewToday,
  onOpenSubject,
  onAddSubject,
  onDeleteSubject,
}) => {
  const [adding, setAdding] = useState(false);
  const [newName, setNewName] = useState('');
  const [newShort, setNewShort] = useState('');
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const globalStats = subjects.reduce(
    (acc, s) => {
      const activeQs = s.questions.filter((q) => !q.archived && q.day > 0);
      acc.totalQuestions += activeQs.length;
      for (const q of activeQs) {
        const a = answers[q.id];
        if (a?.selected) {
          acc.answered += 1;
          if (a.isCorrect) acc.correct += 1;
        }
        if (a?.inErrorBook) acc.errors += 1;
      }
      return acc;
    },
    { totalQuestions: 0, answered: 0, correct: 0, errors: 0 }
  );

  const accuracy =
    globalStats.answered > 0
      ? Math.round((globalStats.correct / globalStats.answered) * 100)
      : 0;

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newName.trim()) return;
    await onAddSubject(newName.trim(), (newShort || newName).trim());
    setNewName('');
    setNewShort('');
    setAdding(false);
  };

  return (
    <div className="space-y-6">
      {/* Hero Banner */}
      <div className="rounded-3xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-900 to-amber-950/30 p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center gap-1.5 rounded-full border border-amber-500/30 bg-amber-500/10 px-3 py-1 text-xs font-semibold text-amber-300">
              <Target className="h-3.5 w-3.5" />
              PC-TO · Perito Oficial (GPS Concursos)
            </div>
            <h1 className="mt-2.5 text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
              Portal de Estudos do Eric
            </h1>
            <p className="mt-1 text-xs sm:text-sm text-slate-400">
              Caderno estilo quadro do professor, treinos de memorização, questões Cebraspe e Tutor IA sincronizados no Firestore.
            </p>
          </div>
        </div>

        {/* KPI Cards */}
        <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-2xl border border-slate-800/90 bg-slate-950/70 p-3.5">
            <div className="text-xs text-slate-400">Questões no banco</div>
            <div className="mt-1 text-2xl font-bold text-white">{globalStats.totalQuestions}</div>
          </div>
          <div className="rounded-2xl border border-slate-800/90 bg-slate-950/70 p-3.5">
            <div className="text-xs text-slate-400">Respondidas</div>
            <div className="mt-1 text-2xl font-bold text-sky-300">{globalStats.answered}</div>
          </div>
          <div className="rounded-2xl border border-slate-800/90 bg-slate-950/70 p-3.5">
            <div className="text-xs text-slate-400">Aproveitamento</div>
            <div className="mt-1 flex items-center gap-1.5 text-2xl font-bold text-emerald-300">
              <CheckCircle2 className="h-5 w-5" />
              {accuracy}%
            </div>
          </div>
          <div className="rounded-2xl border border-slate-800/90 bg-slate-950/70 p-3.5">
            <div className="text-xs text-slate-400">Caderno de Erros</div>
            <div className="mt-1 flex items-center gap-1.5 text-2xl font-bold text-rose-300">
              <AlertOctagon className="h-5 w-5" />
              {globalStats.errors}
            </div>
          </div>
        </div>
      </div>

      {/* Daily Review Planner */}
      <DailyReviewSection
        todayKey={todayKey}
        subjects={subjects}
        dailyPlan={dailyPlan}
        reviewQueue={reviewQueue}
        answers={answers}
        drillAttempts={drillAttempts}
        onUpdatePlan={onUpdateDailyPlan}
        onSendToReview={onSendToReview}
        onReopenReviewToday={onReopenReviewToday}
        onOpenSubject={(id, tab) => onOpenSubject(id, tab)}
      />

      {/* Subjects Grid */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-white">Matérias</h2>
          <button
            type="button"
            onClick={() => setAdding((v) => !v)}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:border-amber-400/50 hover:text-amber-300"
          >
            <Plus className="h-4 w-4" />
            Nova matéria
          </button>
        </div>

        {adding && (
          <form
            onSubmit={handleCreate}
            className="rounded-2xl border border-amber-500/40 bg-slate-900 p-4 flex flex-col sm:flex-row gap-2.5"
          >
            <input
              type="text"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="Nome completo (ex.: Direito Penal)"
              className="flex-1 rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-amber-400 focus:outline-none"
            />
            <input
              type="text"
              value={newShort}
              onChange={(e) => setNewShort(e.target.value)}
              placeholder="Nome curto (ex.: Penal)"
              className="sm:w-44 rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-amber-400 focus:outline-none"
            />
            <button
              type="submit"
              className="rounded-xl bg-amber-500 px-4 py-2 text-sm font-bold text-slate-950 hover:bg-amber-400"
            >
              Criar
            </button>
          </form>
        )}

        <div className="grid gap-4 md:grid-cols-2">
          {subjects.map((s) => {
            const activeQs = s.questions.filter((q) => !q.archived && q.day > 0);
            const subErrors = activeQs.filter((q) => answers[q.id]?.inErrorBook).length;
            const subAnswered = activeQs.filter((q) => answers[q.id]?.selected).length;
            const latestDrill = s.drills[0];
            const latestAttempt = latestDrill ? drillAttempts[latestDrill.id] : undefined;
            const Icon =
              s.icon === 'Scale' ? Scale : s.icon === 'Network' ? Network : BookOpen;
            const iconColorClass =
              s.color === 'sky'
                ? 'bg-sky-500/15 text-sky-300 border border-sky-500/30'
                : s.color === 'emerald'
                  ? 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30'
                  : 'bg-amber-500/15 text-amber-300 border border-amber-500/30';

            return (
              <div
                key={s.id}
                className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-slate-900/70 p-5 transition hover:border-amber-500/40"
              >
                <div>
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-3">
                      <div
                        className={`flex h-11 w-11 items-center justify-center rounded-2xl ${iconColorClass}`}
                      >
                        <Icon className="h-5 w-5" />
                      </div>
                      <div>
                        <h3 className="text-base font-bold text-white">{s.name}</h3>
                        <p className="text-xs text-slate-400">
                          {s.summarySections.length} tópicos · {activeQs.length} questões ·{' '}
                          {s.memoryTables.length} tabelas flash
                        </p>
                      </div>
                    </div>

                    <button
                      type="button"
                      disabled={deletingId === s.id}
                      onClick={async () => {
                        const ok = window.confirm(
                          `Excluir a matéria "${s.name}" e todos os seus resumos, questões e treinos?`
                        );
                        if (!ok) return;
                        setDeletingId(s.id);
                        try {
                          await onDeleteSubject(s.id);
                        } finally {
                          setDeletingId(null);
                        }
                      }}
                      title="Excluir matéria"
                      className="rounded-lg border border-slate-800 bg-slate-950/70 p-1.5 text-slate-500 transition hover:border-rose-500/40 hover:text-rose-400 disabled:opacity-40"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>

                  {/* Quick metrics */}
                  <div className="mt-4 flex flex-wrap gap-2 text-xs">
                    <span className="rounded-lg bg-slate-950 px-2.5 py-1 text-slate-300 border border-slate-800">
                      Respondidas: <strong>{subAnswered}/{activeQs.length}</strong>
                    </span>
                    {subErrors > 0 && (
                      <button
                        type="button"
                        onClick={() => onOpenSubject(s.id, 'questoes', true)}
                        className="rounded-lg bg-rose-500/15 px-2.5 py-1 text-rose-300 border border-rose-500/30 hover:bg-rose-500/25"
                      >
                        Revisar {subErrors} erro(s)
                      </button>
                    )}
                    {latestAttempt && (
                      <span className="rounded-lg bg-emerald-500/15 px-2.5 py-1 text-emerald-300 border border-emerald-500/30">
                        Último treino: {latestAttempt.score}/{latestAttempt.total}
                      </span>
                    )}
                  </div>
                </div>

                {/* Action shortcuts */}
                <div className="mt-5 grid grid-cols-3 gap-2 pt-3 border-t border-slate-800/80">
                  <button
                    type="button"
                    onClick={() => onOpenSubject(s.id, 'resumo')}
                    className="flex items-center justify-center gap-1.5 rounded-xl bg-slate-950 py-2 text-xs font-semibold text-slate-200 border border-slate-800 hover:border-amber-400/50"
                  >
                    <BookMarked className="h-3.5 w-3.5 text-amber-400" />
                    Caderno
                  </button>
                  <button
                    type="button"
                    onClick={() => onOpenSubject(s.id, 'memorizacao')}
                    className="flex items-center justify-center gap-1.5 rounded-xl bg-slate-950 py-2 text-xs font-semibold text-slate-200 border border-slate-800 hover:border-amber-400/50"
                  >
                    <Brain className="h-3.5 w-3.5 text-violet-400" />
                    Treino
                  </button>
                  <button
                    type="button"
                    onClick={() => onOpenSubject(s.id, 'questoes')}
                    className="flex items-center justify-center gap-1.5 rounded-xl bg-amber-500 py-2 text-xs font-bold text-slate-950 hover:bg-amber-400"
                  >
                    Questões
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

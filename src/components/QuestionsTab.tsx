import React, { useMemo, useState } from 'react';
import {
  Scissors,
  CheckCircle2,
  XCircle,
  ExternalLink,
  AlertTriangle,
  RotateCcw,
  MessageSquare,
  Filter,
} from 'lucide-react';
import type { Subject, Question, QuestionAnswer } from '../types';

interface QuestionsTabProps {
  subject: Subject;
  answers: Record<string, QuestionAnswer>;
  onSaveAnswer: (questionId: string, answer: QuestionAnswer) => Promise<void>;
  onAskTutorAboutQuestion: (q: Question) => void;
  initialStatusFilter?: 'all' | 'pending' | 'errors' | 'correct';
}

function confidenceStyle(conf: string): string {
  const c = conf.toLowerCase();
  if (c.includes('oficial')) return 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30';
  if (c.includes('autoral')) return 'bg-violet-500/15 text-violet-300 border-violet-500/30';
  if (c.includes('blog')) return 'bg-sky-500/15 text-sky-300 border-sky-500/30';
  return 'bg-amber-500/15 text-amber-300 border-amber-500/30';
}

export const QuestionsTab: React.FC<QuestionsTabProps> = ({
  subject,
  answers,
  onSaveAnswer,
  onAskTutorAboutQuestion,
  initialStatusFilter = 'all',
}) => {
  const days = useMemo(() => {
    const set = new Set(subject.questions.map((q) => q.day));
    return Array.from(set).sort((a, b) => a - b);
  }, [subject.questions]);

  const [selectedDay, setSelectedDay] = useState<number | 'all'>(days[0] ?? 'all');
  const [selectedTopic, setSelectedTopic] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<'all' | 'pending' | 'errors' | 'correct'>(
    initialStatusFilter
  );

  // Local draft selections before pressing "Responder"
  const [draftSelected, setDraftSelected] = useState<Record<string, string>>({});
  const [draftEliminated, setDraftEliminated] = useState<Record<string, string[]>>({});
  const [retrying, setRetrying] = useState<Record<string, boolean>>({});

  const filteredQuestions = useMemo(() => {
    return subject.questions.filter((q) => {
      if (selectedDay !== 'all' && q.day !== selectedDay) return false;
      if (selectedTopic !== 'all' && q.topicCode !== selectedTopic) return false;
      const ans = answers[q.id];
      if (statusFilter === 'pending' && ans?.selected) return false;
      if (statusFilter === 'errors' && !ans?.inErrorBook) return false;
      if (statusFilter === 'correct' && !ans?.isCorrect) return false;
      return true;
    });
  }, [subject.questions, selectedDay, selectedTopic, statusFilter, answers]);

  const stats = useMemo(() => {
    let answered = 0;
    let correct = 0;
    let errors = 0;
    for (const q of subject.questions) {
      const a = answers[q.id];
      if (a?.selected) {
        answered++;
        if (a.isCorrect) correct++;
      }
      if (a?.inErrorBook) errors++;
    }
    return { total: subject.questions.length, answered, correct, errors };
  }, [subject.questions, answers]);

  const toggleEliminate = (qId: string, optKey: string) => {
    setDraftEliminated((prev) => {
      const current = prev[qId] ?? answers[qId]?.eliminated ?? [];
      const exists = current.includes(optKey);
      const next = exists ? current.filter((k) => k !== optKey) : [...current, optKey];
      return { ...prev, [qId]: next };
    });
  };

  const handleConfirm = async (q: Question) => {
    const selected = draftSelected[q.id];
    if (!selected) return;
    const prev = answers[q.id];
    const expected = q.answer.trim().toUpperCase();
    const isCorrect = selected.toUpperCase() === expected;

    const payload: QuestionAnswer = {
      selected,
      eliminated: draftEliminated[q.id] ?? prev?.eliminated ?? [],
      isCorrect,
      attempts: (prev?.attempts ?? 0) + 1,
      lastAnsweredAt: new Date().toISOString(),
      inErrorBook: !isCorrect,
    };

    setRetrying((r) => ({ ...r, [q.id]: false }));
    await onSaveAnswer(q.id, payload);
  };

  return (
    <div className="space-y-4">
      {/* Stats + Filters */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
            <Filter className="h-4 w-4 text-amber-400" />
            <span>
              {stats.answered}/{stats.total} respondidas ·{' '}
              <span className="text-emerald-400">{stats.correct} certas</span> ·{' '}
              <span className="text-rose-400">{stats.errors} no Caderno de Erros</span>
            </span>
          </div>
          <span className="text-[11px] text-slate-400">
            Dica: use a ✂️ para riscar alternativas eliminadas
          </span>
        </div>

        {/* Day selector */}
        <div className="flex gap-1.5 overflow-x-auto pb-1">
          <button
            type="button"
            onClick={() => setSelectedDay('all')}
            className={`shrink-0 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
              selectedDay === 'all'
                ? 'border-amber-400 bg-amber-500/20 text-amber-200'
                : 'border-slate-800 bg-slate-950 text-slate-400 hover:text-slate-200'
            }`}
          >
            Todos os dias ({subject.questions.length})
          </button>
          {days.map((d) => (
            <button
              key={d}
              type="button"
              onClick={() => setSelectedDay(d)}
              className={`shrink-0 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
                selectedDay === d
                  ? 'border-amber-400 bg-amber-500/20 text-amber-200'
                  : 'border-slate-800 bg-slate-950 text-slate-400 hover:text-slate-200'
              }`}
            >
              Dia {d}
            </button>
          ))}
        </div>

        {/* Status + Topic filters */}
        <div className="flex flex-wrap gap-2">
          <select
            value={statusFilter}
            onChange={(e) =>
              setStatusFilter(e.target.value as 'all' | 'pending' | 'errors' | 'correct')
            }
            className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-amber-400/60 focus:outline-none"
          >
            <option value="all">Status: Todas</option>
            <option value="pending">Pendentes</option>
            <option value="errors">Caderno de Erros ({stats.errors})</option>
            <option value="correct">Acertadas ({stats.correct})</option>
          </select>

          <select
            value={selectedTopic}
            onChange={(e) => setSelectedTopic(e.target.value)}
            className="max-w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-amber-400/60 focus:outline-none"
          >
            <option value="all">Tema: Todos</option>
            {Object.entries(subject.topicCodes).map(([code, label]) => (
              <option key={code} value={code}>
                {code} · {label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Question Cards */}
      {filteredQuestions.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-800 bg-slate-900/40 p-8 text-center text-sm text-slate-400">
          Nenhuma questão encontrada com esses filtros.
        </div>
      ) : (
        <div className="space-y-4">
          {filteredQuestions.map((q) => {
            const saved = answers[q.id];
            const isAnswered = Boolean(saved?.selected) && !retrying[q.id];
            const chosen = isAnswered ? saved?.selected : draftSelected[q.id];
            const eliminated = draftEliminated[q.id] ?? saved?.eliminated ?? [];
            const topicName = subject.topicCodes[q.topicCode];

            return (
              <article
                key={q.id}
                className="rounded-2xl border border-slate-800 bg-slate-900/65 p-4 sm:p-5 space-y-4"
              >
                {/* Header */}
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <span className="rounded-lg bg-amber-500/20 px-2 py-0.5 font-mono font-bold text-amber-300 border border-amber-500/30">
                      {q.code}
                    </span>
                    <span className="rounded-lg bg-slate-800 px-2 py-0.5 text-slate-300">
                      Dia {q.day}
                    </span>
                    <span className="rounded-lg bg-slate-800/70 px-2 py-0.5 text-slate-400">
                      {q.type === 'ce' ? 'Certo / Errado' : 'Múltipla Escolha'}
                    </span>
                    {topicName && (
                      <span className="text-slate-400 hidden sm:inline">· {topicName}</span>
                    )}
                  </div>

                  <div className="flex flex-wrap items-center gap-1.5">
                    <span
                      className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${confidenceStyle(
                        q.confidence
                      )}`}
                    >
                      {q.confidence}
                    </span>
                    {q.examUrl && (
                      <a
                        href={q.examUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 rounded-full border border-slate-700 bg-slate-950 px-2 py-0.5 text-[11px] text-sky-400 hover:border-sky-400/50"
                      >
                        Prova <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>
                </div>

                {/* Metadata line */}
                <div className="text-[11px] text-slate-400">
                  {[q.board, q.organ, q.role, q.year].filter(Boolean).join(' · ')}
                </div>

                {/* Prompt */}
                <div className="whitespace-pre-line text-sm leading-relaxed text-slate-100">
                  {q.prompt}
                </div>

                {/* Options */}
                <div className="space-y-2">
                  {q.options.map((opt) => {
                    const isEliminated = eliminated.includes(opt.key);
                    const isSelected = chosen === opt.key;
                    const isCorrectOpt = isAnswered && q.answer.toUpperCase() === opt.key.toUpperCase();
                    const isWrongSelected = isAnswered && isSelected && !isCorrectOpt;

                    let cardCls =
                      'border-slate-800 bg-slate-950/70 hover:border-slate-600 text-slate-200';
                    if (isCorrectOpt) {
                      cardCls = 'border-emerald-500 bg-emerald-500/15 text-emerald-100';
                    } else if (isWrongSelected) {
                      cardCls = 'border-rose-500 bg-rose-500/15 text-rose-100';
                    } else if (isSelected) {
                      cardCls = 'border-amber-400 bg-amber-500/15 text-amber-100';
                    }

                    return (
                      <div key={opt.key} className="flex items-stretch gap-2">
                        {!isAnswered && (
                          <button
                            type="button"
                            title="Riscar / eliminar alternativa"
                            onClick={() => toggleEliminate(q.id, opt.key)}
                            className={`flex shrink-0 items-center justify-center rounded-xl border px-2.5 transition ${
                              isEliminated
                                ? 'border-rose-500/50 bg-rose-500/20 text-rose-300'
                                : 'border-slate-800 bg-slate-950 text-slate-500 hover:text-slate-300'
                            }`}
                          >
                            <Scissors className="h-3.5 w-3.5" />
                          </button>
                        )}
                        <button
                          type="button"
                          disabled={isAnswered}
                          onClick={() =>
                            setDraftSelected((prev) => ({ ...prev, [q.id]: opt.key }))
                          }
                          className={`flex flex-1 items-start gap-2.5 rounded-xl border px-3.5 py-2.5 text-left text-xs sm:text-sm transition ${cardCls} ${
                            isEliminated && !isAnswered ? 'opacity-45 line-through' : ''
                          }`}
                        >
                          <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-md bg-slate-800 font-mono text-xs font-bold text-slate-200">
                            {opt.key}
                          </span>
                          <span className="leading-relaxed">{opt.text}</span>
                        </button>
                      </div>
                    );
                  })}
                </div>

                {/* Action bar */}
                {!isAnswered ? (
                  <div className="flex items-center justify-between gap-2 pt-1">
                    <button
                      type="button"
                      disabled={!draftSelected[q.id]}
                      onClick={() => handleConfirm(q)}
                      className="rounded-xl bg-amber-500 px-5 py-2 text-xs sm:text-sm font-bold text-slate-950 transition hover:bg-amber-400 disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      Responder
                    </button>
                    <button
                      type="button"
                      onClick={() => onAskTutorAboutQuestion(q)}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-300 hover:border-sky-400/50 hover:text-sky-300"
                    >
                      <MessageSquare className="h-3.5 w-3.5" />
                      Tirar dúvida
                    </button>
                  </div>
                ) : (
                  <div
                    className={`rounded-xl border p-3.5 space-y-2 ${
                      saved?.isCorrect
                        ? 'border-emerald-500/40 bg-emerald-500/10'
                        : 'border-rose-500/40 bg-rose-500/10'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2 text-sm font-bold">
                        {saved?.isCorrect ? (
                          <>
                            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                            <span className="text-emerald-300">Acertou! Gabarito: {q.answer}</span>
                          </>
                        ) : (
                          <>
                            <XCircle className="h-4 w-4 text-rose-400" />
                            <span className="text-rose-300">
                              Errou (você marcou {saved?.selected}) · Gabarito: {q.answer}
                            </span>
                          </>
                        )}
                      </div>
                      <div className="flex gap-1.5">
                        <button
                          type="button"
                          onClick={() => {
                            setDraftSelected((prev) => ({ ...prev, [q.id]: '' }));
                            setRetrying((r) => ({ ...r, [q.id]: true }));
                          }}
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-[11px] text-slate-300 hover:bg-slate-800"
                        >
                          <RotateCcw className="h-3 w-3" /> Refazer
                        </button>
                        <button
                          type="button"
                          onClick={() => onAskTutorAboutQuestion(q)}
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-[11px] text-sky-300 hover:border-sky-400/50"
                        >
                          <MessageSquare className="h-3 w-3" /> Tutor IA
                        </button>
                      </div>
                    </div>

                    {q.lawWarning && (
                      <div className="flex items-center gap-1.5 text-xs font-medium text-amber-300">
                        <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
                        <span>Atenção: mudança legislativa recente mencionada no comentário.</span>
                      </div>
                    )}

                    {q.explanation && (
                      <p className="text-xs sm:text-sm leading-relaxed text-slate-200">
                        {q.explanation}
                      </p>
                    )}
                  </div>
                )}
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
};

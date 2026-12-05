import React, { useMemo, useState } from 'react';
import {
  Search,
  ChevronDown,
  ChevronRight,
  Calendar,
  BookMarked,
  GraduationCap,
  Zap,
  Layers,
  Headphones,
} from 'lucide-react';
import { MarkdownBoard } from './MarkdownBoard';
import { LessonAudioPlayer } from './LessonAudioPlayer';
import type { Subject } from '../types';

interface SummaryTabProps {
  subject: Subject;
}

type ViewMode = 'lesson' | 'board' | 'both';

export const SummaryTab: React.FC<SummaryTabProps> = ({ subject }) => {
  const hasLessons = useMemo(
    () => subject.summarySections.some((s) => Boolean(s.lessonMarkdown || s.audioPath)),
    [subject.summarySections]
  );

  const [query, setQuery] = useState('');
  const [showEnvios, setShowEnvios] = useState(false);
  const [collapsed, setCollapsed] = useState<Record<string, boolean>>({});
  const [viewMode, setViewMode] = useState<ViewMode>(hasLessons ? 'lesson' : 'board');

  const effectiveMode: ViewMode = hasLessons ? viewMode : 'board';

  const filteredSections = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return subject.summarySections;
    return subject.summarySections.filter(
      (s) =>
        s.title.toLowerCase().includes(q) ||
        s.markdown.toLowerCase().includes(q) ||
        (s.lessonMarkdown || '').toLowerCase().includes(q)
    );
  }, [subject.summarySections, query]);

  const toggleSection = (id: string) => {
    setCollapsed((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const scrollToSection = (id: string) => {
    setCollapsed((prev) => ({ ...prev, [id]: false }));
    setTimeout(() => {
      document.getElementById(`summary-${id}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 30);
  };

  return (
    <div className="space-y-4">
      {/* Search + Mode Switcher + Legend */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
        <div className="relative">
          <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Buscar no caderno (ex.: colisão, segmentar, IPSec, flagrante, reescrita)..."
            className="w-full rounded-xl border border-slate-700/80 bg-slate-950 py-2.5 pr-4 pl-10 text-sm text-slate-100 placeholder:text-slate-500 focus:border-amber-400/60 focus:outline-none"
          />
        </div>

        {/* Lesson vs Fast Board Switcher (only shown when subject has lessons/audio) */}
        {hasLessons && (
          <div className="flex flex-wrap items-center gap-2 pt-0.5">
            <button
              type="button"
              onClick={() => setViewMode('lesson')}
              className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
                effectiveMode === 'lesson'
                  ? 'border-emerald-400/60 bg-emerald-500/20 text-emerald-200'
                  : 'border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-500'
              }`}
            >
              <GraduationCap className="h-3.5 w-3.5" />
              Aula do Zero + Áudio
            </button>
            <button
              type="button"
              onClick={() => setViewMode('board')}
              className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
                effectiveMode === 'board'
                  ? 'border-amber-400/60 bg-amber-500/20 text-amber-200'
                  : 'border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-500'
              }`}
            >
              <Zap className="h-3.5 w-3.5" />
              Caderno Rápido (Revisão)
            </button>
            <button
              type="button"
              onClick={() => setViewMode('both')}
              className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
                effectiveMode === 'both'
                  ? 'border-sky-400/60 bg-sky-500/20 text-sky-200'
                  : 'border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-500'
              }`}
            >
              <Layers className="h-3.5 w-3.5" />
              Aula + Caderno juntos
            </button>
          </div>
        )}

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="rounded-full bg-amber-500/15 px-2.5 py-1 text-amber-200 border border-amber-500/30">
            ⚠️ Pegadinha Cebraspe
          </span>
          <span className="rounded-full bg-rose-500/15 px-2.5 py-1 text-rose-200 border border-rose-500/30">
            ✏️ Correção do caderno
          </span>
          <span className="rounded-full bg-violet-500/15 px-2.5 py-1 text-violet-200 border border-violet-500/30">
            🧠 Mnemônico
          </span>
          <span className="rounded-full bg-emerald-500/15 px-2.5 py-1 text-emerald-200 border border-emerald-500/30">
            🆕 Novidade
          </span>
        </div>

        {subject.envios.length > 0 && (
          <div className="pt-1">
            <button
              type="button"
              onClick={() => setShowEnvios((v) => !v)}
              className="flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-slate-200"
            >
              <Calendar className="h-3.5 w-3.5" />
              Histórico de aulas / envios ({subject.envios.length})
              {showEnvios ? <ChevronDown className="h-3.5 w-3.5" /> : <ChevronRight className="h-3.5 w-3.5" />}
            </button>
            {showEnvios && (
              <ul className="mt-2 space-y-1.5 rounded-xl bg-slate-950/70 p-3 text-xs text-slate-300 border border-slate-800/80">
                {subject.envios.map((env, idx) => (
                  <li key={idx} className="leading-relaxed">
                    • {env}
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>

      {/* Quick index pills */}
      {!query && subject.summarySections.length > 0 && (
        <div className="flex gap-2 overflow-x-auto pb-1">
          {subject.summarySections.map((sec) => (
            <button
              key={sec.id}
              type="button"
              onClick={() => scrollToSection(sec.id)}
              className="shrink-0 rounded-xl border border-slate-800 bg-slate-900/80 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-amber-400/50 hover:text-amber-200"
            >
              {sec.title}
            </button>
          ))}
        </div>
      )}

      {/* Sections */}
      {filteredSections.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-800 bg-slate-900/40 p-8 text-center">
          <BookMarked className="mx-auto mb-2 h-7 w-7 text-slate-500" />
          <p className="text-sm text-slate-400">
            Nenhum tópico encontrado. Você pode enviar uma foto do caderno na aba <strong>Tutor IA</strong> para gerar o resumo automaticamente!
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {filteredSections.map((sec) => {
            const isCollapsed = Boolean(collapsed[sec.id]);
            const hasSectionLesson = Boolean(sec.lessonMarkdown);
            return (
              <section
                key={sec.id}
                id={`summary-${sec.id}`}
                className="overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/60"
              >
                <button
                  type="button"
                  onClick={() => toggleSection(sec.id)}
                  className="flex w-full items-center justify-between gap-3 bg-slate-900/90 px-4 py-3.5 text-left transition hover:bg-slate-800/70"
                >
                  <div className="flex flex-wrap items-center gap-2 min-w-0">
                    <h2 className="text-base font-bold text-white">{sec.title}</h2>
                    {sec.audioPath && (
                      <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/35 bg-emerald-500/15 px-2 py-0.5 text-[10px] font-semibold text-emerald-300">
                        <Headphones className="h-3 w-3" />
                        Áudio-Aula
                      </span>
                    )}
                  </div>
                  {isCollapsed ? (
                    <ChevronRight className="h-5 w-5 shrink-0 text-slate-400" />
                  ) : (
                    <ChevronDown className="h-5 w-5 shrink-0 text-slate-400" />
                  )}
                </button>
                {!isCollapsed && (
                  <div className="border-t border-slate-800/80 p-4">
                    {sec.audioPath && (
                      <LessonAudioPlayer
                        sectionId={sec.id}
                        title={sec.title}
                        audioPath={sec.audioPath}
                      />
                    )}

                    {effectiveMode === 'lesson' && hasSectionLesson && (
                      <div className="space-y-3">
                        <MarkdownBoard content={sec.lessonMarkdown!} />
                        <div className="pt-2 border-t border-slate-800/80 flex justify-end">
                          <button
                            type="button"
                            onClick={() => setViewMode('board')}
                            className="inline-flex items-center gap-1.5 rounded-xl border border-amber-500/35 bg-amber-500/10 px-3 py-1.5 text-xs font-semibold text-amber-300 hover:bg-amber-500/20"
                          >
                            <Zap className="h-3.5 w-3.5" />
                            Já entendi — ver Caderno Rápido (tabelas de prova)
                          </button>
                        </div>
                      </div>
                    )}

                    {(effectiveMode === 'board' || !hasSectionLesson) && (
                      <MarkdownBoard content={sec.markdown} />
                    )}

                    {effectiveMode === 'both' && hasSectionLesson && (
                      <div className="space-y-6">
                        <MarkdownBoard content={sec.lessonMarkdown!} />
                        <div className="rounded-2xl border border-amber-500/30 bg-slate-950/70 p-4">
                          <div className="mb-3 inline-flex items-center gap-1.5 rounded-full border border-amber-500/30 bg-amber-500/10 px-3 py-1 text-xs font-bold text-amber-300">
                            <Zap className="h-3.5 w-3.5" />
                            Caderno Rápido — Tabelas & Pegadinhas de Prova
                          </div>
                          <MarkdownBoard content={sec.markdown} />
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
};

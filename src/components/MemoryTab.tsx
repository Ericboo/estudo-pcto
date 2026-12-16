import React, { useEffect, useMemo, useState } from 'react';
import {
  Brain,
  CheckCircle2,
  XCircle,
  HelpCircle,
  RotateCcw,
  Sparkles,
  Trophy,
  Table2,
  MessageSquare,
} from 'lucide-react';
import type { Subject, DrillAttempt, MemoryTable } from '../types';

const NAO_SEI = 'Não sei';

interface MemoryTabProps {
  subject: Subject;
  drillAttempts: Record<string, DrillAttempt>;
  onSaveDrillAttempt: (drillId: string, attempt: DrillAttempt) => Promise<void>;
  onAskTutor: (prompt: string) => void;
}

/**
 * Monta as opções de dropdown de uma célula:
 * - Se `cellOptions["${rIdx}-${cIdx}"]` existir, usa exclusivamente essa lista individual
 *   (garantindo a inclusão da resposta esperada) + "Não sei", evitando misturar temas.
 * - Caso contrário, usa os valores únicos daquela coluna na tabela + "Não sei".
 */
function buildCellOptions(
  header: string,
  rows: string[][],
  rIdx: number,
  colIdx: number,
  cellOptions?: Record<string, string[]>
): string[] {
  const set = new Set<string>();
  const custom =
    cellOptions?.[`r${rIdx}_c${colIdx}`] || cellOptions?.[`${rIdx}-${colIdx}`];

  if (Array.isArray(custom) && custom.length > 0) {
    for (const opt of custom) {
      const val = String(opt || '').trim();
      if (val && val !== NAO_SEI) set.add(val);
    }
    const expected = (rows[rIdx]?.[colIdx] || '').trim();
    if (expected) set.add(expected);
  } else {
    const h = header.toLowerCase();
    if (h.includes('lista') || h.includes('rol')) {
      set.add('Está no rol');
      set.add('Não está no rol');
    }
    if (h.includes('preventiva') || h === 'resposta') {
      set.add('Cabe');
      set.add('Não cabe');
    }

    for (const row of rows) {
      const val = (row[colIdx] || '').trim();
      if (val) set.add(val);
    }
  }

  const sorted = Array.from(set).sort((a, b) => a.localeCompare(b, 'pt-BR'));
  sorted.push(NAO_SEI);
  return sorted;
}

export const MemoryTab: React.FC<MemoryTabProps> = ({
  subject,
  drillAttempts,
  onSaveDrillAttempt,
  onAskTutor,
}) => {
  const [subMode, setSubMode] = useState<'treino' | 'tabelas'>(
    subject.drills.length > 0 ? 'treino' : 'tabelas'
  );
  const [selectedDrillId, setSelectedDrillId] = useState<string>(
    subject.drills[0]?.id || ''
  );

  // Interactive drill state
  const [tableAnswers, setTableAnswers] = useState<Record<string, string>>({});
  const [vfAnswers, setVfAnswers] = useState<Record<string, 'V' | 'F' | 'NS'>>({});
  const [checklistDone, setChecklistDone] = useState<string[]>([]);
  const [graded, setGraded] = useState(false);

  // Interactive Flash-Tables state (dropdowns per table!)
  const [flashAnswers, setFlashAnswers] = useState<Record<string, Record<string, string>>>({});
  const [flashGraded, setFlashGraded] = useState<Record<string, boolean>>({});

  useEffect(() => {
    const firstId = subject.drills[0]?.id || '';
    setSelectedDrillId(firstId);
    setSubMode(subject.drills.length > 0 ? 'treino' : 'tabelas');
  }, [subject.id, subject.drills]);

  // Hydrate Flash-Table saved attempts
  useEffect(() => {
    const nextAns: Record<string, Record<string, string>> = {};
    const nextGraded: Record<string, boolean> = {};
    for (const mt of subject.memoryTables) {
      const saved = drillAttempts[`flash-${mt.id}`];
      if (saved) {
        nextAns[mt.id] = saved.tableAnswers || {};
        nextGraded[mt.id] = true;
      }
    }
    setFlashAnswers(nextAns);
    setFlashGraded(nextGraded);
  }, [subject.memoryTables, drillAttempts]);

  const activeDrill = useMemo(
    () => subject.drills.find((d) => d.id === selectedDrillId) || subject.drills[0],
    [subject.drills, selectedDrillId]
  );

  useEffect(() => {
    if (!activeDrill) return;
    const saved = drillAttempts[activeDrill.id];
    if (saved) {
      setTableAnswers(saved.tableAnswers || {});
      setVfAnswers(saved.vfAnswers || {});
      setChecklistDone(saved.checklistDone || []);
      setGraded(true);
    } else {
      setTableAnswers({});
      setVfAnswers({});
      setChecklistDone([]);
      setGraded(false);
    }
  }, [activeDrill?.id, drillAttempts]);

  const totalDrillItems = useMemo(() => {
    if (!activeDrill) return 0;
    const tableCount = activeDrill.tableExercises.reduce(
      (acc, te) =>
        acc + te.rows.reduce((rAcc, row) => rAcc + Math.max(0, row.length - 1), 0),
      0
    );
    const vfCount = activeDrill.vfBlocks.reduce((acc, blk) => acc + blk.items.length, 0);
    return tableCount + vfCount;
  }, [activeDrill]);

  const answeredDrillCount =
    Object.values(tableAnswers).filter(Boolean).length + Object.keys(vfAnswers).length;

  const handleGradeDrill = async () => {
    if (!activeDrill) return;
    let score = 0;
    const wrongItems: string[] = [];

    // Grade table dropdowns
    for (const te of activeDrill.tableExercises) {
      te.rows.forEach((row, rIdx) => {
        const rowLabel = row[0] || `Linha ${rIdx + 1}`;
        row.forEach((expected, cIdx) => {
          if (cIdx === 0) return;
          const cellId = `${te.id}-${rIdx}-${cIdx}`;
          const chosen = tableAnswers[cellId] || '';
          const colName = te.headers[cIdx] || `Coluna ${cIdx}`;
          if (chosen.trim().toLowerCase() === expected.trim().toLowerCase()) {
            score += 1;
          } else {
            const label = chosen === NAO_SEI ? 'marcou "Não sei"' : chosen ? `respondeu "${chosen}"` : 'em branco';
            wrongItems.push(`[Tabela] ${rowLabel} (${colName}): ${label} · correto: "${expected}"`);
          }
        });
      });
    }

    // Grade V/F blocks
    for (const blk of activeDrill.vfBlocks) {
      for (const item of blk.items) {
        const chosen = vfAnswers[item.key];
        const expected = item.isTrue ? 'V' : 'F';
        if (chosen === expected) {
          score += 1;
        } else {
          const label = chosen === 'NS' ? 'marcou "Não sei"' : chosen ? `marcou "${chosen}"` : 'em branco';
          wrongItems.push(`[V/F ${item.key}] ${item.statement}: ${label} · correto: ${item.isTrue ? 'Verdadeira' : 'Falsa'}`);
        }
      }
    }

    setGraded(true);
    await onSaveDrillAttempt(activeDrill.id, {
      tableAnswers,
      vfAnswers,
      checklistDone,
      score,
      total: totalDrillItems,
      completedAt: new Date().toISOString(),
      wrongItems,
    });
  };

  const handleResetDrill = () => {
    setTableAnswers({});
    setVfAnswers({});
    setGraded(false);
  };

  const handleGradeFlashTable = async (mt: MemoryTable) => {
    const ansMap = flashAnswers[mt.id] || {};
    let score = 0;
    let total = 0;
    const wrongItems: string[] = [];

    mt.rows.forEach((row, rIdx) => {
      const rowLabel = row[0] || `Linha ${rIdx + 1}`;
      row.forEach((expected, cIdx) => {
        if (cIdx === 0) return;
        total += 1;
        const cellId = `${mt.id}-${rIdx}-${cIdx}`;
        const chosen = ansMap[cellId] || '';
        const colName = mt.headers[cIdx] || `Coluna ${cIdx}`;
        if (chosen.trim().toLowerCase() === expected.trim().toLowerCase()) {
          score += 1;
        } else {
          const label = chosen === NAO_SEI ? 'marcou "Não sei"' : chosen ? `respondeu "${chosen}"` : 'em branco';
          wrongItems.push(`[Flash: ${mt.title}] ${rowLabel} (${colName}): ${label} · correto: "${expected}"`);
        }
      });
    });

    setFlashGraded((prev) => ({ ...prev, [mt.id]: true }));
    await onSaveDrillAttempt(`flash-${mt.id}`, {
      tableAnswers: ansMap,
      vfAnswers: {},
      checklistDone: [],
      score,
      total,
      completedAt: new Date().toISOString(),
      wrongItems,
    });
  };

  const handleResetFlashTable = (mtId: string) => {
    setFlashAnswers((prev) => ({ ...prev, [mtId]: {} }));
    setFlashGraded((prev) => ({ ...prev, [mtId]: false }));
  };

  const handleSendDrillToTutor = () => {
    if (!activeDrill) return;
    const attempt = drillAttempts[activeDrill.id];
    const wrongs = attempt?.wrongItems || [];
    const prompt =
      wrongs.length > 0
        ? `Acabei de fazer o treino "${activeDrill.title}" (${attempt?.score}/${attempt?.total}). Pode corrigir meus erros e itens que marquei "Não sei", apontar quais são erros reiterados em relação aos treinos anteriores e me dizer exatamente o que devo revisar hoje?\n\nMeus erros/Não sei:\n${wrongs.map((w) => `- ${w}`).join('\n')}`
        : `Fechei o treino "${activeDrill.title}" com ${attempt?.score}/${attempt?.total}! Qual deve ser o foco do próximo treino?`;
    onAskTutor(prompt);
  };

  const handleSendFlashToTutor = (mt: MemoryTable) => {
    const attempt = drillAttempts[`flash-${mt.id}`];
    const wrongs = attempt?.wrongItems || [];
    const prompt = `Fiz a tabela flash "${mt.title}" (${attempt?.score ?? 0}/${attempt?.total ?? 0}). Pode explicar meus erros/itens "Não sei", checar se são erros reiterados e me dar uma dica rápida de memorização?\n\n${wrongs.map((w) => `- ${w}`).join('\n')}`;
    onAskTutor(prompt);
  };

  return (
    <div className="space-y-4">
      {/* Sub-mode switcher */}
      <div className="grid grid-cols-2 gap-2 rounded-2xl border border-slate-800 bg-slate-900/70 p-1.5">
        <button
          type="button"
          onClick={() => setSubMode('treino')}
          className={`flex items-center justify-center gap-2 rounded-xl px-3 py-2 text-xs sm:text-sm font-semibold transition ${
            subMode === 'treino'
              ? 'bg-amber-500 text-slate-950 shadow'
              : 'text-slate-300 hover:bg-slate-800'
          }`}
        >
          <Brain className="h-4 w-4" />
          Treino do Dia ({subject.drills.length})
        </button>
        <button
          type="button"
          onClick={() => setSubMode('tabelas')}
          className={`flex items-center justify-center gap-2 rounded-xl px-3 py-2 text-xs sm:text-sm font-semibold transition ${
            subMode === 'tabelas'
              ? 'bg-amber-500 text-slate-950 shadow'
              : 'text-slate-300 hover:bg-slate-800'
          }`}
        >
          <Table2 className="h-4 w-4" />
          Tabelas Flash ({subject.memoryTables.length})
        </button>
      </div>

      {/* MODE 1: TREINO DO DIA */}
      {subMode === 'treino' && (
        <>
          {!activeDrill ? (
            <div className="rounded-2xl border border-dashed border-slate-800 bg-slate-900/50 p-8 text-center space-y-3">
              <Brain className="mx-auto h-9 w-9 text-amber-400" />
              <h3 className="text-base font-semibold text-white">
                Ainda não há treino diário para {subject.shortName}
              </h3>
              <p className="text-sm text-slate-400">
                Peça ao Tutor IA para gerar o Dia 1 focado nos seus resumos e erros recentes!
              </p>
              <button
                type="button"
                onClick={() =>
                  onAskTutor(
                    `Gere o próximo treino diário de memorização para ${subject.shortName} focado nos meus erros recentes e nos tópicos do resumo.`
                  )
                }
                className="inline-flex items-center gap-2 rounded-xl bg-amber-500 px-4 py-2.5 text-sm font-semibold text-slate-950 hover:bg-amber-400"
              >
                <Sparkles className="h-4 w-4" />
                Gerar treino com Tutor IA
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              {/* Day selector */}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex gap-1.5 overflow-x-auto pb-1">
                  {subject.drills.map((d) => {
                    const attempt = drillAttempts[d.id];
                    const selected = d.id === activeDrill.id;
                    return (
                      <button
                        key={d.id}
                        type="button"
                        onClick={() => setSelectedDrillId(d.id)}
                        className={`shrink-0 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
                          selected
                            ? 'border-amber-400 bg-amber-500/20 text-amber-200'
                            : 'border-slate-800 bg-slate-900 text-slate-400 hover:text-slate-200'
                        }`}
                      >
                        {d.title}
                        {attempt ? ` · ${attempt.score}/${attempt.total}` : ''}
                      </button>
                    );
                  })}
                </div>
                {graded && (
                  <div className="flex gap-1.5">
                    <button
                      type="button"
                      onClick={handleSendDrillToTutor}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-sky-500/20 border border-sky-400/40 px-3 py-1.5 text-xs font-semibold text-sky-200 hover:bg-sky-500/30"
                    >
                      <MessageSquare className="h-3.5 w-3.5" />
                      Analisar erros no Tutor IA
                    </button>
                    <button
                      type="button"
                      onClick={handleResetDrill}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-slate-800"
                    >
                      <RotateCcw className="h-3.5 w-3.5" />
                      Refazer
                    </button>
                  </div>
                )}
              </div>

              {/* Intro + Score banner */}
              <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-bold text-white">{activeDrill.title}</h2>
                    {activeDrill.intro && (
                      <p className="mt-1 text-xs sm:text-sm text-slate-300 leading-relaxed">
                        {activeDrill.intro}
                      </p>
                    )}
                  </div>
                  {graded && drillAttempts[activeDrill.id] && (
                    <div className="shrink-0 rounded-xl border border-emerald-500/40 bg-emerald-500/15 px-3 py-2 text-center">
                      <Trophy className="mx-auto h-4 w-4 text-emerald-300" />
                      <div className="text-sm font-bold text-emerald-200">
                        {drillAttempts[activeDrill.id].score}/{drillAttempts[activeDrill.id].total}
                      </div>
                    </div>
                  )}
                </div>

                {/* Foco de hoje */}
                {activeDrill.focusItems.length > 0 && (
                  <div className="space-y-2 pt-2 border-t border-slate-800">
                    <div className="text-xs font-semibold uppercase tracking-wider text-amber-300">
                      🎯 Foco de hoje (regras quentes)
                    </div>
                    <div className="grid gap-2">
                      {activeDrill.focusItems.map((fi, idx) => (
                        <div
                          key={idx}
                          className="rounded-xl bg-slate-950/70 border border-slate-800/80 px-3 py-2 text-xs sm:text-sm"
                        >
                          <div className="text-slate-100">{fi.rule}</div>
                          {fi.example && (
                            <div className="mt-1 text-xs text-amber-300/90">
                              Ex.: {fi.example}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Table Exercises with Dropdowns + "Não sei" */}
              {activeDrill.tableExercises.map((te) => (
                <div
                  key={te.id}
                  className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4 space-y-3"
                >
                  <div className="flex items-center justify-between gap-2">
                    <h3 className="text-sm font-bold text-amber-300">{te.title}</h3>
                    <span className="text-[11px] text-slate-400">
                      Escolha no dropdown (ou &quot;Não sei&quot;)
                    </span>
                  </div>
                  <div className="overflow-x-auto rounded-xl border border-slate-800">
                    <table className="w-full min-w-[460px] text-left text-xs sm:text-sm">
                      <thead className="bg-slate-800/80 text-xs uppercase text-slate-300">
                        <tr>
                          {te.headers.map((h, i) => (
                            <th key={i} className="px-3 py-2 font-semibold">
                              {h}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {te.rows.map((row, rIdx) => (
                          <tr key={rIdx} className="border-t border-slate-800/70">
                            {row.map((expected, cIdx) => {
                              if (cIdx === 0) {
                                return (
                                  <td key={cIdx} className="px-3 py-2.5 align-top font-medium text-white">
                                    {expected}
                                  </td>
                                );
                              }
                              const cellId = `${te.id}-${rIdx}-${cIdx}`;
                              const chosen = tableAnswers[cellId] || '';
                              const options = buildCellOptions(
                                te.headers[cIdx] || '',
                                te.rows,
                                rIdx,
                                cIdx,
                                te.cellOptions
                              );
                              const isRight =
                                graded && chosen.trim().toLowerCase() === expected.trim().toLowerCase();
                              const isNaoSei = graded && chosen === NAO_SEI;
                              const isWrong = graded && !isRight;

                              return (
                                <td key={cIdx} className="px-3 py-2 align-top">
                                  <select
                                    disabled={graded}
                                    value={chosen}
                                    onChange={(e) =>
                                      setTableAnswers((prev) => ({
                                        ...prev,
                                        [cellId]: e.target.value,
                                      }))
                                    }
                                    className={`w-full rounded-lg border px-2.5 py-2 text-xs sm:text-sm transition focus:outline-none ${
                                      isRight
                                        ? 'border-emerald-500 bg-emerald-500/15 text-emerald-200'
                                        : isNaoSei
                                          ? 'border-amber-500 bg-amber-500/15 text-amber-200'
                                          : isWrong
                                            ? 'border-rose-500 bg-rose-500/15 text-rose-200'
                                            : 'border-slate-700 bg-slate-950 text-slate-100 focus:border-amber-400'
                                    }`}
                                  >
                                    <option value="">Selecione...</option>
                                    {options.map((opt) => (
                                      <option key={opt} value={opt} className="bg-slate-950 text-slate-100">
                                        {opt}
                                      </option>
                                    ))}
                                  </select>
                                  {isWrong && (
                                    <div className="mt-1.5 text-[11px] font-medium text-emerald-300">
                                      ✓ Correto: {expected}
                                    </div>
                                  )}
                                </td>
                              );
                            })}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              ))}

              {/* V / F / Não sei Blocks */}
              {activeDrill.vfBlocks.map((blk) => (
                <div
                  key={blk.id}
                  className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4 space-y-3"
                >
                  <h3 className="text-sm font-bold text-amber-300">{blk.title}</h3>
                  <div className="space-y-2.5">
                    {blk.items.map((item) => {
                      const chosen = vfAnswers[item.key];
                      const expected = item.isTrue ? 'V' : 'F';
                      const isRight = graded && chosen === expected;
                      const isWrong = graded && chosen !== expected;

                      return (
                        <div
                          key={item.key}
                          className={`rounded-xl border p-3 transition ${
                            isRight
                              ? 'border-emerald-500/50 bg-emerald-500/10'
                              : isWrong
                                ? 'border-rose-500/50 bg-rose-500/10'
                                : 'border-slate-800 bg-slate-950/60'
                          }`}
                        >
                          <div className="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
                            <p className="text-xs sm:text-sm text-slate-100 leading-relaxed">
                              <span className="mr-1.5 font-mono text-xs text-slate-500">
                                {item.key}
                              </span>
                              {item.statement}
                            </p>
                            <div className="flex shrink-0 gap-1.5">
                              {(['V', 'F', 'NS'] as const).map((opt) => {
                                const active = chosen === opt;
                                const label = opt === 'V' ? 'V' : opt === 'F' ? 'F' : 'Não sei';
                                return (
                                  <button
                                    key={opt}
                                    type="button"
                                    disabled={graded}
                                    onClick={() =>
                                      setVfAnswers((prev) => ({ ...prev, [item.key]: opt }))
                                    }
                                    className={`rounded-lg border px-2.5 py-1.5 text-xs font-semibold transition ${
                                      active
                                        ? opt === 'V'
                                          ? 'border-emerald-400 bg-emerald-500 text-slate-950'
                                          : opt === 'F'
                                            ? 'border-rose-400 bg-rose-500 text-white'
                                            : 'border-amber-400 bg-amber-500 text-slate-950'
                                        : 'border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-500'
                                    } disabled:cursor-default`}
                                  >
                                    {label}
                                  </button>
                                );
                              })}
                            </div>
                          </div>

                          {graded && (
                            <div className="mt-2 flex items-start gap-2 border-t border-slate-800/70 pt-2 text-xs">
                              {isRight ? (
                                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
                              ) : chosen === 'NS' || !chosen ? (
                                <HelpCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
                              ) : (
                                <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-400" />
                              )}
                              <span className="text-slate-200">
                                <strong>Gabarito: {item.isTrue ? 'Verdadeira' : 'Falsa'}.</strong>{' '}
                                {item.explanation}
                              </span>
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              ))}

              {/* Checklist de domínio */}
              {activeDrill.checklist.length > 0 && (
                <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4 space-y-2.5">
                  <h3 className="text-sm font-bold text-sky-300">Checklist de domínio</h3>
                  {activeDrill.checklist.map((item, idx) => {
                    const checked = checklistDone.includes(item);
                    return (
                      <label
                        key={idx}
                        className="flex cursor-pointer items-start gap-2.5 rounded-xl border border-slate-800/80 bg-slate-950/60 px-3 py-2 text-xs sm:text-sm text-slate-200 hover:border-slate-700"
                      >
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() =>
                            setChecklistDone((prev) =>
                              prev.includes(item)
                                ? prev.filter((x) => x !== item)
                                : [...prev, item]
                            )
                          }
                          className="mt-0.5 h-4 w-4 accent-amber-500"
                        />
                        <span className={checked ? 'line-through text-slate-500' : ''}>
                          {item}
                        </span>
                      </label>
                    );
                  })}
                </div>
              )}

              {/* Grade action */}
              {!graded && totalDrillItems > 0 && (
                <button
                  type="button"
                  onClick={handleGradeDrill}
                  className="w-full rounded-2xl bg-amber-500 py-3.5 text-sm font-bold text-slate-950 shadow-lg shadow-amber-500/20 transition hover:bg-amber-400"
                >
                  Corrigir Treino e Salvar Placar ({answeredDrillCount}/{totalDrillItems} respondidos)
                </button>
              )}

              {graded && (
                <button
                  type="button"
                  onClick={handleSendDrillToTutor}
                  className="flex w-full items-center justify-center gap-2 rounded-2xl border border-sky-400/50 bg-sky-500/15 py-3 text-sm font-bold text-sky-200 transition hover:bg-sky-500/25"
                >
                  <Sparkles className="h-4 w-4" />
                  Pedir correção, erros reiterados e plano de revisão ao Tutor IA
                </button>
              )}
            </div>
          )}
        </>
      )}

      {/* MODE 2: TABELAS FLASH (MESMO FORMATO DE DROPDOWN + "NÃO SEI" + CORREÇÃO) */}
      {subMode === 'tabelas' && (
        <div className="space-y-4">
          {subject.memoryTables.map((mt) => {
            const isTableGraded = Boolean(flashGraded[mt.id]);
            const ansMap = flashAnswers[mt.id] || {};
            const savedAttempt = drillAttempts[`flash-${mt.id}`];

            return (
              <div
                key={mt.id}
                className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4 space-y-3"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <h3 className="text-sm sm:text-base font-bold text-white">{mt.title}</h3>
                    {mt.description && (
                      <p className="mt-0.5 text-xs text-slate-400">{mt.description}</p>
                    )}
                  </div>
                  <div className="flex items-center gap-1.5">
                    {isTableGraded && savedAttempt && (
                      <span className="rounded-lg border border-emerald-500/40 bg-emerald-500/15 px-2.5 py-1 text-xs font-bold text-emerald-200">
                        {savedAttempt.score}/{savedAttempt.total}
                      </span>
                    )}
                    {isTableGraded && (
                      <>
                        <button
                          type="button"
                          onClick={() => handleSendFlashToTutor(mt)}
                          className="inline-flex items-center gap-1 rounded-lg border border-sky-400/40 bg-sky-500/15 px-2.5 py-1 text-xs font-semibold text-sky-200 hover:bg-sky-500/25"
                        >
                          <MessageSquare className="h-3.5 w-3.5" />
                          Tutor IA
                        </button>
                        <button
                          type="button"
                          onClick={() => handleResetFlashTable(mt.id)}
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1 text-xs text-slate-300 hover:border-amber-400/50"
                        >
                          <RotateCcw className="h-3.5 w-3.5" />
                          Refazer
                        </button>
                      </>
                    )}
                  </div>
                </div>

                <div className="overflow-x-auto rounded-xl border border-slate-800">
                  <table className="w-full min-w-[460px] text-left text-xs sm:text-sm">
                    <thead className="bg-slate-800/80 text-xs uppercase text-slate-300">
                      <tr>
                        {mt.headers.map((h, i) => (
                          <th key={i} className="px-3 py-2 font-semibold">
                            {h}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {mt.rows.map((row, rIdx) => (
                        <tr key={rIdx} className="border-t border-slate-800/70">
                          {row.map((expected, cIdx) => {
                            if (cIdx === 0) {
                              return (
                                <td key={cIdx} className="px-3 py-2.5 align-top font-semibold text-amber-200">
                                  {expected}
                                </td>
                              );
                            }
                            const cellId = `${mt.id}-${rIdx}-${cIdx}`;
                            const chosen = ansMap[cellId] || '';
                            const options = buildCellOptions(
                              mt.headers[cIdx] || '',
                              mt.rows,
                              rIdx,
                              cIdx,
                              mt.cellOptions
                            );
                            const isRight =
                              isTableGraded &&
                              chosen.trim().toLowerCase() === expected.trim().toLowerCase();
                            const isNaoSei = isTableGraded && chosen === NAO_SEI;
                            const isWrong = isTableGraded && !isRight;

                            return (
                              <td key={cIdx} className="px-3 py-2 align-top">
                                <select
                                  disabled={isTableGraded}
                                  value={chosen}
                                  onChange={(e) =>
                                    setFlashAnswers((prev) => ({
                                      ...prev,
                                      [mt.id]: {
                                        ...(prev[mt.id] || {}),
                                        [cellId]: e.target.value,
                                      },
                                    }))
                                  }
                                  className={`w-full rounded-lg border px-2.5 py-2 text-xs sm:text-sm transition focus:outline-none ${
                                    isRight
                                      ? 'border-emerald-500 bg-emerald-500/15 text-emerald-200'
                                      : isNaoSei
                                        ? 'border-amber-500 bg-amber-500/15 text-amber-200'
                                        : isWrong
                                          ? 'border-rose-500 bg-rose-500/15 text-rose-200'
                                          : 'border-slate-700 bg-slate-950 text-slate-100 focus:border-amber-400'
                                  }`}
                                >
                                  <option value="">Selecione...</option>
                                  {options.map((opt) => (
                                    <option key={opt} value={opt} className="bg-slate-950 text-slate-100">
                                      {opt}
                                    </option>
                                  ))}
                                </select>
                                {isWrong && (
                                  <div className="mt-1.5 text-[11px] font-medium text-emerald-300">
                                    ✓ Correto: {expected}
                                  </div>
                                )}
                              </td>
                            );
                          })}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {!isTableGraded && (
                  <button
                    type="button"
                    onClick={() => handleGradeFlashTable(mt)}
                    className="w-full rounded-xl bg-amber-500 py-2.5 text-xs sm:text-sm font-bold text-slate-950 transition hover:bg-amber-400"
                  >
                    Corrigir Tabela e Salvar
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

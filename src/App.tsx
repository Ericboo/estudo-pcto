import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { onAuthStateChanged, signInWithPopup, signOut, type User } from 'firebase/auth';
import {
  LayoutDashboard,
  BookMarked,
  Brain,
  ListChecks,
  Sparkles,
  LogOut,
  LogIn,
  ShieldCheck,
  Loader2,
  Cloud,
  CloudOff,
  ChevronLeft,
} from 'lucide-react';
import { auth, googleProvider, isFirebaseConfigured } from './lib/firebase';
import {
  loadAllSubjects,
  loadUserAnswers,
  saveQuestionAnswer,
  loadDrillAttempts,
  saveDrillAttempt,
  loadChatSession,
  saveChatSession,
  createNewSubject,
  deleteSubject,
  loadDailyPlan,
  saveDailyPlan,
  loadReviewQueue,
  saveSubjectReviewState,
} from './lib/firestoreStore';
import {
  addDaysSkippingSunday,
  createEmptyDailyPlan,
  nextIntervalForCount,
  toLocalDateKey,
} from './lib/reviewSchedule';
import { Dashboard } from './components/Dashboard';
import { SummaryTab } from './components/SummaryTab';
import { MemoryTab } from './components/MemoryTab';
import { QuestionsTab } from './components/QuestionsTab';
import { TutorTab } from './components/TutorTab';
import type {
  Subject,
  QuestionAnswer,
  DrillAttempt,
  ChatMessage,
  ActiveTab,
  Question,
  DailyPlan,
  SubjectReviewState,
} from './types';

export function App() {
  const [user, setUser] = useState<User | null>(null);
  const [authReady, setAuthReady] = useState(!isFirebaseConfigured);
  const [authError, setAuthError] = useState('');

  const todayKey = useMemo(() => toLocalDateKey(), []);
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [answers, setAnswers] = useState<Record<string, QuestionAnswer>>({});
  const [drillAttempts, setDrillAttempts] = useState<Record<string, DrillAttempt>>({});
  const [dailyPlan, setDailyPlan] = useState<DailyPlan>(() =>
    createEmptyDailyPlan(toLocalDateKey(), 2)
  );
  const [reviewQueue, setReviewQueue] = useState<Record<string, SubjectReviewState>>({});
  const [chatBySubject, setChatBySubject] = useState<Record<string, ChatMessage[]>>({});
  const [loadingData, setLoadingData] = useState(true);
  const [dataError, setDataError] = useState('');

  const [activeSubjectId, setActiveSubjectId] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<ActiveTab>('resumo');
  const [questionsInitialFilter, setQuestionsInitialFilter] = useState<'all' | 'errors'>('all');
  const [tutorDraft, setTutorDraft] = useState<string>('');

  // Auth listener
  useEffect(() => {
    if (!isFirebaseConfigured || !auth) return;
    const authInstance = auth;
    return onAuthStateChanged(authInstance, (u) => {
      setAuthError('');
      setUser(u);
      setAuthReady(true);
    });
  }, []);

  const uid = isFirebaseConfigured ? user?.uid : 'local-preview';

  const refreshAllData = useCallback(async () => {
    if (isFirebaseConfigured && !user) {
      setLoadingData(false);
      return;
    }
    setLoadingData(true);
    setDataError('');
    try {
      const [subs, ans, drills, plan, queue] = await Promise.all([
        loadAllSubjects(uid),
        loadUserAnswers(uid),
        loadDrillAttempts(uid),
        loadDailyPlan(todayKey, uid),
        loadReviewQueue(uid),
      ]);
      setSubjects(subs);
      setAnswers(ans);
      setDrillAttempts(drills);
      setDailyPlan(plan || createEmptyDailyPlan(todayKey, 2));
      setReviewQueue(queue);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      if (msg.toLowerCase().includes('permission') && auth) {
        setAuthError('Esta conta Google não tem permissão para acessar este portal.');
        await signOut(auth);
        setUser(null);
      } else {
        setDataError(`Erro ao sincronizar com Firestore: ${msg}`);
      }
    } finally {
      setLoadingData(false);
    }
  }, [todayKey, uid, user]);

  useEffect(() => {
    if (authReady) {
      refreshAllData();
    }
  }, [authReady, refreshAllData]);

  // Load chat when subject changes
  useEffect(() => {
    if (!activeSubjectId || (isFirebaseConfigured && !user)) return;
    loadChatSession(activeSubjectId, uid).then((msgs) => {
      setChatBySubject((prev) => ({ ...prev, [activeSubjectId]: msgs }));
    });
  }, [activeSubjectId, uid, user]);

  const activeSubject = useMemo(
    () => subjects.find((s) => s.id === activeSubjectId) || null,
    [subjects, activeSubjectId]
  );

  const handleLogin = async () => {
    if (!auth) return;
    setAuthError('');
    try {
      await signInWithPopup(auth, googleProvider);
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : 'Não foi possível entrar com o Google.');
    }
  };

  const handleSaveAnswer = async (questionId: string, ans: QuestionAnswer) => {
    setAnswers((prev) => ({ ...prev, [questionId]: ans }));
    await saveQuestionAnswer(questionId, ans, uid);
  };

  const handleSaveDrillAttempt = async (drillId: string, attempt: DrillAttempt) => {
    setDrillAttempts((prev) => ({ ...prev, [drillId]: attempt }));
    await saveDrillAttempt(drillId, attempt, uid);
  };

  const handleUpdateDailyPlan = async (next: DailyPlan) => {
    setDailyPlan(next);
    await saveDailyPlan(next, uid);
  };

  const handleSendToReview = async (subjectId: string) => {
    const now = new Date().toISOString();
    const nextPlan: DailyPlan = {
      ...dailyPlan,
      progress: {
        ...dailyPlan.progress,
        [subjectId]: {
          summaryDone: true,
          memoryDone: true,
          questionsDone: true,
          sentToReview: true,
          sentAt: now,
        },
      },
      updatedAt: now,
    };

    const prevState = reviewQueue[subjectId];
    const nextCount = (prevState?.reviewCount ?? 0) + 1;
    const intervalDays = nextIntervalForCount(nextCount);
    const nextReviewDate = addDaysSkippingSunday(todayKey, intervalDays);
    const nextReviewState: SubjectReviewState = {
      subjectId,
      reviewCount: nextCount,
      lastReviewedDate: todayKey,
      nextReviewDate,
      intervalDays,
      updatedAt: now,
    };

    setDailyPlan(nextPlan);
    setReviewQueue((prev) => ({ ...prev, [subjectId]: nextReviewState }));
    await Promise.all([
      saveDailyPlan(nextPlan, uid),
      saveSubjectReviewState(nextReviewState, uid),
    ]);
  };

  const handleReopenReviewToday = async (subjectId: string) => {
    const now = new Date().toISOString();
    const curProg = dailyPlan.progress[subjectId];
    const nextPlan: DailyPlan = {
      ...dailyPlan,
      progress: {
        ...dailyPlan.progress,
        [subjectId]: {
          summaryDone: curProg?.summaryDone ?? true,
          memoryDone: curProg?.memoryDone ?? true,
          questionsDone: curProg?.questionsDone ?? true,
          sentToReview: false,
        },
      },
      updatedAt: now,
    };
    setDailyPlan(nextPlan);

    const prevState = reviewQueue[subjectId];
    if (prevState && prevState.lastReviewedDate === todayKey && prevState.reviewCount > 0) {
      const revertedCount = Math.max(0, prevState.reviewCount - 1);
      const nextReviewState: SubjectReviewState = {
        subjectId,
        reviewCount: revertedCount,
        nextReviewDate: todayKey,
        intervalDays: 0,
        updatedAt: now,
      };
      setReviewQueue((prev) => ({ ...prev, [subjectId]: nextReviewState }));
      await Promise.all([
        saveDailyPlan(nextPlan, uid),
        saveSubjectReviewState(nextReviewState, uid),
      ]);
      return;
    }

    await saveDailyPlan(nextPlan, uid);
  };

  const handleUpdateMessages = async (subjectId: string, next: ChatMessage[]) => {
    setChatBySubject((prev) => ({ ...prev, [subjectId]: next }));
    await saveChatSession(subjectId, next, uid);
  };

  const handleAddSubject = async (name: string, shortName: string) => {
    const slug = name
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/(^-|-$)/g, '');
    const newSub: Subject = {
      id: slug || `materia-${Date.now()}`,
      slug: slug || `materia-${Date.now()}`,
      name,
      shortName,
      icon: 'BookOpen',
      color: subjects.length % 2 === 0 ? 'amber' : 'sky',
      order: subjects.length + 1,
      envios: [],
      topicCodes: {},
      summarySections: [],
      questions: [],
      drills: [],
      memoryTables: [],
    };
    await createNewSubject(newSub, uid);
    setSubjects((prev) => [...prev, newSub]);
  };

  const handleDeleteSubject = async (subjectId: string) => {
    await deleteSubject(subjectId, uid);
    setSubjects((prev) => prev.filter((s) => s.id !== subjectId));
    if (activeSubjectId === subjectId) {
      setActiveSubjectId(null);
    }
  };

  const handleOpenSubject = (
    subjectId: string,
    tab: ActiveTab = 'resumo',
    onlyErrors = false
  ) => {
    setActiveSubjectId(subjectId);
    setActiveTab(tab);
    setQuestionsInitialFilter(onlyErrors ? 'errors' : 'all');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleAskTutorAboutQuestion = (q: Question) => {
    setTutorDraft(
      `Pode me explicar melhor a questão ${q.code} (Gabarito: ${q.answer})? Qual é a pegadinha da banca aqui?\n\nEnunciado: "${q.prompt.slice(0, 300)}"`
    );
    setActiveTab('tutor');
  };

  // Auth Gate when Firebase is configured
  if (!authReady) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-slate-300">
        <Loader2 className="h-7 w-7 animate-spin text-amber-400" />
      </div>
    );
  }

  if (isFirebaseConfigured && !user) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center bg-slate-950 px-4 text-center">
        <div className="w-full max-w-sm rounded-3xl border border-slate-800 bg-slate-900/80 p-7 shadow-2xl space-y-5">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-amber-500/15 text-amber-400 border border-amber-500/30">
            <ShieldCheck className="h-7 w-7" />
          </div>
          <div>
            <h1 className="text-xl font-extrabold text-white">Estudo PC-TO</h1>
            <p className="mt-1 text-xs text-slate-400">
              Portal privado de estudos sincronizado com Firestore e Tutor IA. Faça login com sua conta Google autorizada.
            </p>
          </div>
          {authError && (
            <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-200">
              {authError}
            </div>
          )}
          <button
            type="button"
            onClick={handleLogin}
            className="flex w-full items-center justify-center gap-2 rounded-2xl bg-amber-500 py-3 text-sm font-bold text-slate-950 transition hover:bg-amber-400"
          >
            <LogIn className="h-4 w-4" />
            Entrar com Google
          </button>
        </div>
      </div>
    );
  }

  const tabs: Array<{ id: ActiveTab; label: string; icon: React.FC<{ className?: string }> }> = [
    { id: 'resumo', label: 'Caderno', icon: BookMarked },
    { id: 'memorizacao', label: 'Memorizar', icon: Brain },
    { id: 'questoes', label: 'Questões', icon: ListChecks },
    { id: 'tutor', label: 'Tutor IA', icon: Sparkles },
  ];

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 pb-20 md:pb-8">
      {/* Top Navbar */}
      <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-slate-950/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-2.5 min-w-0">
            {activeSubject ? (
              <button
                type="button"
                onClick={() => setActiveSubjectId(null)}
                className="flex items-center gap-1 rounded-xl border border-slate-800 bg-slate-900 px-2.5 py-1.5 text-xs font-semibold text-slate-300 hover:border-amber-400/50 hover:text-amber-300"
              >
                <ChevronLeft className="h-4 w-4" />
                <span className="hidden sm:inline">Início</span>
              </button>
            ) : (
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-amber-500/15 text-amber-400 border border-amber-500/30">
                <LayoutDashboard className="h-4 w-4" />
              </div>
            )}
            <span className="truncate text-sm sm:text-base font-bold text-white">
              {activeSubject ? activeSubject.name : 'Estudo PC-TO'}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-medium ${
                isFirebaseConfigured
                  ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
                  : 'border-amber-500/30 bg-amber-500/10 text-amber-200'
              }`}
            >
              {isFirebaseConfigured ? (
                <>
                  <Cloud className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Firestore ativo</span>
                </>
              ) : (
                <>
                  <CloudOff className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Preview local</span>
                </>
              )}
            </span>

            {isFirebaseConfigured && auth && (
              <button
                type="button"
                onClick={() => auth && signOut(auth)}
                title="Sair"
                className="rounded-xl border border-slate-800 bg-slate-900 p-2 text-slate-400 hover:text-rose-300"
              >
                <LogOut className="h-4 w-4" />
              </button>
            )}
          </div>
        </div>

        {/* Desktop subject tab bar */}
        {activeSubject && (
          <div className="hidden md:block border-t border-slate-800/70 bg-slate-900/50">
            <div className="mx-auto flex max-w-6xl gap-1 px-4 py-1.5">
              {tabs.map((t) => {
                const Icon = t.icon;
                const active = activeTab === t.id;
                return (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => setActiveTab(t.id)}
                    className={`flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold transition ${
                      active
                        ? 'bg-amber-500 text-slate-950 shadow'
                        : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                    }`}
                  >
                    <Icon className="h-4 w-4" />
                    {t.label}
                  </button>
                );
              })}
            </div>
          </div>
        )}
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-5xl px-4 py-5">
        {dataError && (
          <div className="mb-4 rounded-2xl border border-rose-500/40 bg-rose-500/10 p-4 text-xs sm:text-sm text-rose-200">
            {dataError}
          </div>
        )}
        {loadingData ? (
          <div className="flex flex-col items-center justify-center py-20 gap-3 text-slate-400">
            <Loader2 className="h-8 w-8 animate-spin text-amber-400" />
            <span className="text-sm">Carregando seus estudos...</span>
          </div>
        ) : !activeSubject ? (
          <Dashboard
            todayKey={todayKey}
            subjects={subjects}
            answers={answers}
            drillAttempts={drillAttempts}
            dailyPlan={dailyPlan}
            reviewQueue={reviewQueue}
            onUpdateDailyPlan={handleUpdateDailyPlan}
            onSendToReview={handleSendToReview}
            onReopenReviewToday={handleReopenReviewToday}
            onOpenSubject={handleOpenSubject}
            onAddSubject={handleAddSubject}
            onDeleteSubject={handleDeleteSubject}
          />
        ) : (
          <>
            {activeTab === 'resumo' && (
              <SummaryTab key={activeSubject.id} subject={activeSubject} />
            )}
            {activeTab === 'memorizacao' && (
              <MemoryTab
                subject={activeSubject}
                drillAttempts={drillAttempts}
                onSaveDrillAttempt={handleSaveDrillAttempt}
                onAskTutor={(prompt) => {
                  setTutorDraft(prompt);
                  setActiveTab('tutor');
                }}
              />
            )}
            {activeTab === 'questoes' && (
              <QuestionsTab
                key={`${activeSubject.id}-${questionsInitialFilter}`}
                subject={activeSubject}
                answers={answers}
                onSaveAnswer={handleSaveAnswer}
                onAskTutorAboutQuestion={handleAskTutorAboutQuestion}
                initialStatusFilter={questionsInitialFilter}
              />
            )}
            {activeTab === 'tutor' && (
              <TutorTab
                subject={activeSubject}
                answers={answers}
                drillAttempts={drillAttempts}
                messages={chatBySubject[activeSubject.id] || []}
                onUpdateMessages={(next) => handleUpdateMessages(activeSubject.id, next)}
                onDataMutated={refreshAllData}
                uid={uid}
                draftPrompt={tutorDraft}
                onConsumeDraftPrompt={() => setTutorDraft('')}
              />
            )}
          </>
        )}
      </main>

      {/* Mobile Bottom Navigation when inside a subject */}
      {activeSubject && (
        <nav className="fixed inset-x-0 bottom-0 z-30 border-t border-slate-800 bg-slate-950/95 backdrop-blur-md md:hidden">
          <div className="grid grid-cols-4 px-2 py-1.5">
            {tabs.map((t) => {
              const Icon = t.icon;
              const active = activeTab === t.id;
              return (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setActiveTab(t.id)}
                  className={`flex flex-col items-center gap-0.5 rounded-xl py-1.5 text-[11px] font-semibold transition ${
                    active ? 'text-amber-400' : 'text-slate-400'
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  <span>{t.label}</span>
                </button>
              );
            })}
          </div>
        </nav>
      )}
    </div>
  );
}

export default App;

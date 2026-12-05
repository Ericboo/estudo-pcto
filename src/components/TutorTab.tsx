import React, { useEffect, useRef, useState } from 'react';
import {
  Send,
  Camera,
  Sparkles,
  CheckCircle2,
  X,
  Loader2,
  Trash2,
  AlertCircle,
} from 'lucide-react';
import { MarkdownBoard } from './MarkdownBoard';
import { sendTutorMessage } from '../lib/tutorAi';
import { isFirebaseConfigured } from '../lib/firebase';
import type { Subject, QuestionAnswer, DrillAttempt, ChatMessage } from '../types';

interface TutorTabProps {
  subject: Subject;
  answers: Record<string, QuestionAnswer>;
  drillAttempts: Record<string, DrillAttempt>;
  messages: ChatMessage[];
  onUpdateMessages: (next: ChatMessage[]) => Promise<void>;
  onDataMutated: () => Promise<void>;
  uid?: string;
  draftPrompt?: string;
  onConsumeDraftPrompt?: () => void;
}

export const TutorTab: React.FC<TutorTabProps> = ({
  subject,
  answers,
  drillAttempts,
  messages,
  onUpdateMessages,
  onDataMutated,
  uid,
  draftPrompt,
  onConsumeDraftPrompt,
}) => {
  const [input, setInput] = useState('');
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, [input]);

  useEffect(() => {
    if (draftPrompt) {
      setInput(draftPrompt);
      onConsumeDraftPrompt?.();
    }
  }, [draftPrompt, onConsumeDraftPrompt]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length, loading]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setImageFile(file);
    const reader = new FileReader();
    reader.onloadend = () => setImagePreview(reader.result as string);
    reader.readAsDataURL(file);
  };

  const clearImage = () => {
    setImageFile(null);
    setImagePreview('');
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const handleSend = async (overrideText?: string) => {
    const text = (overrideText ?? input).trim();
    if (!text && !imageFile) return;
    if (loading) return;

    setError('');
    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      role: 'user',
      text: text || '(Foto do caderno/quadro enviada)',
      imagePreview: imagePreview || undefined,
      createdAt: new Date().toISOString(),
    };

    const nextWithUser = [...messages, userMsg];
    await onUpdateMessages(nextWithUser);
    setInput('');
    const fileToSend = imageFile;
    clearImage();
    setLoading(true);

    try {
      const response = await sendTutorMessage({
        subject,
        answers,
        drillAttempts,
        history: messages,
        userText: text || 'Transcreva esta foto do caderno/quadro, verifique se há algum erro frente à legislação atual e atualize o resumo desta matéria no estilo quadro do professor.',
        imageFile: fileToSend,
        uid,
      });

      const modelMsg: ChatMessage = {
        id: `m-${Date.now()}`,
        role: 'model',
        text: response.text,
        toolActions: response.toolActions,
        createdAt: new Date().toISOString(),
      };

      await onUpdateMessages([...nextWithUser, modelMsg]);
      if (response.mutatedData) {
        await onDataMutated();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erro ao falar com o Tutor IA.');
    } finally {
      setLoading(false);
    }
  };

  const quickChips = [
    'Gere um treino de memorização focado nos meus erros recentes',
    'Crie 3 questões Cebraspe (C/E) autorais sobre o último tópico do resumo',
    'Monte uma tabela flash sobre os pontos que mais caem nesta matéria',
  ];

  return (
    <div className="flex h-[calc(100vh-14.5rem)] min-h-[460px] flex-col rounded-2xl border border-slate-800 bg-slate-900/60 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800 bg-slate-900/90 px-4 py-3">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-amber-500/20 text-amber-300">
            <Sparkles className="h-4 w-4" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-white">Tutor IA · {subject.shortName}</h2>
            <p className="text-[11px] text-slate-400">
              Gemini 3.8 Flash · lê seu resumo/erros e grava direto no Firestore
            </p>
          </div>
        </div>
        {messages.length > 0 && (
          <button
            type="button"
            onClick={() => onUpdateMessages([])}
            title="Limpar conversa"
            className="rounded-lg border border-slate-800 p-1.5 text-slate-400 hover:border-rose-500/40 hover:text-rose-300"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        )}
      </div>

      {!isFirebaseConfigured && (
        <div className="flex items-center gap-2 border-b border-amber-500/30 bg-amber-500/10 px-4 py-2 text-xs text-amber-200">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>
            Modo preview local: conecte o projeto Firebase (AI Logic) para ativar o chat real no celular.
          </span>
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="mx-auto max-w-lg py-6 text-center space-y-4">
            <p className="text-sm text-slate-300">
              Tire dúvidas na aula, envie <strong>foto do caderno ou do quadro</strong> 📷, ou peça para criar tabelas, treinos e questões direto no seu banco.
            </p>
            <div className="flex flex-col gap-2">
              {quickChips.map((chip, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => handleSend(chip)}
                  className="rounded-xl border border-slate-800 bg-slate-950/70 px-3.5 py-2.5 text-left text-xs text-slate-200 transition hover:border-amber-400/50 hover:text-amber-200"
                >
                  ✨ {chip}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((m) => (
            <div
              key={m.id}
              className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}
            >
              <div
                className={`max-w-[92%] sm:max-w-[82%] rounded-2xl px-4 py-3 text-sm ${
                  m.role === 'user'
                    ? 'bg-amber-500 text-slate-950 font-medium'
                    : 'border border-slate-800 bg-slate-950/90 text-slate-100'
                }`}
              >
                {m.imagePreview && (
                  <img
                    src={m.imagePreview}
                    alt="Foto enviada"
                    className="mb-2 max-h-56 rounded-xl border border-black/20 object-contain"
                  />
                )}
                {m.role === 'user' ? (
                  <p className="whitespace-pre-wrap">{m.text}</p>
                ) : (
                  <MarkdownBoard content={m.text} />
                )}

                {m.toolActions && m.toolActions.length > 0 && (
                  <div className="mt-3 space-y-1 border-t border-slate-800 pt-2">
                    {m.toolActions.map((act, idx) => (
                      <div
                        key={idx}
                        className="flex items-center gap-1.5 text-xs font-medium text-emerald-300"
                      >
                        <CheckCircle2 className="h-3.5 w-3.5 shrink-0" />
                        <span>{act}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))
        )}

        {loading && (
          <div className="flex items-center gap-2 text-xs text-slate-400">
            <Loader2 className="h-4 w-4 animate-spin text-amber-400" />
            <span>Pensando e verificando seu caderno...</span>
          </div>
        )}

        {error && (
          <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-200">
            {error}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input area */}
      <div className="border-t border-slate-800 bg-slate-900/90 p-3 space-y-2">
        {imagePreview && (
          <div className="relative inline-block">
            <img
              src={imagePreview}
              alt="Prévia"
              className="h-16 rounded-lg border border-amber-400/50 object-cover"
            />
            <button
              type="button"
              onClick={clearImage}
              className="absolute -top-2 -right-2 rounded-full bg-rose-600 p-0.5 text-white shadow"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        )}

        <div className="flex items-end gap-2">
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            capture="environment"
            onChange={handleFileChange}
            className="hidden"
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            title="Tirar foto do quadro ou anexar caderno"
            className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-slate-700 bg-slate-950 text-slate-300 transition hover:border-amber-400/60 hover:text-amber-300"
          >
            <Camera className="h-5 w-5" />
          </button>

          <textarea
            ref={textareaRef}
            rows={2}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            placeholder="Pergunte, envie foto ou peça tabela..."
            className="min-h-[48px] max-h-40 flex-1 resize-none overflow-y-auto rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm leading-snug text-slate-100 placeholder:text-slate-500 focus:border-amber-400/60 focus:outline-none"
          />

          <button
            type="button"
            disabled={loading || (!input.trim() && !imageFile)}
            onClick={() => handleSend()}
            className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-amber-500 text-slate-950 transition hover:bg-amber-400 disabled:opacity-40"
          >
            <Send className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

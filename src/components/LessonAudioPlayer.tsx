import React, { useEffect, useRef, useState } from 'react';
import {
  Play,
  Pause,
  RotateCcw,
  RotateCw,
  Headphones,
  Download,
} from 'lucide-react';

interface LessonAudioPlayerProps {
  sectionId: string;
  title: string;
  audioPath: string;
}

const SPEEDS = [1, 1.25, 1.5, 1.75];
const AUDIO_EVENT = 'estudo-pcto-audio-play';

function formatTime(sec: number): string {
  if (!Number.isFinite(sec) || sec < 0) return '00:00';
  const mins = Math.floor(sec / 60);
  const secs = Math.floor(sec % 60);
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

export const LessonAudioPlayer: React.FC<LessonAudioPlayerProps> = ({
  sectionId,
  title,
  audioPath,
}) => {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [speedIdx, setSpeedIdx] = useState(0);

  const src = `${import.meta.env.BASE_URL}${audioPath.replace(/^\/+/, '')}`;
  const speed = SPEEDS[speedIdx];

  useEffect(() => {
    const onOtherPlay = (ev: Event) => {
      const custom = ev as CustomEvent<string>;
      if (custom.detail !== sectionId && audioRef.current && !audioRef.current.paused) {
        audioRef.current.pause();
        setIsPlaying(false);
      }
    };
    window.addEventListener(AUDIO_EVENT, onOtherPlay);
    return () => window.removeEventListener(AUDIO_EVENT, onOtherPlay);
  }, [sectionId]);

  const togglePlay = async () => {
    const el = audioRef.current;
    if (!el) return;
    if (el.paused) {
      window.dispatchEvent(new CustomEvent(AUDIO_EVENT, { detail: sectionId }));
      el.playbackRate = speed;
      try {
        await el.play();
        setIsPlaying(true);
      } catch {
        setIsPlaying(false);
      }
    } else {
      el.pause();
      setIsPlaying(false);
    }
  };

  const skip = (delta: number) => {
    const el = audioRef.current;
    if (!el) return;
    const next = Math.max(0, Math.min(el.duration || 0, el.currentTime + delta));
    el.currentTime = next;
    setCurrentTime(next);
  };

  const cycleSpeed = () => {
    const nextIdx = (speedIdx + 1) % SPEEDS.length;
    setSpeedIdx(nextIdx);
    if (audioRef.current) {
      audioRef.current.playbackRate = SPEEDS[nextIdx];
    }
  };

  const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = Number(e.target.value);
    if (audioRef.current) {
      audioRef.current.currentTime = val;
    }
    setCurrentTime(val);
  };

  return (
    <div className="mb-4 rounded-2xl border border-emerald-500/35 bg-gradient-to-r from-emerald-950/45 via-slate-900 to-slate-900 p-3.5 sm:p-4">
      <audio
        ref={audioRef}
        src={src}
        preload="metadata"
        onTimeUpdate={(e) => setCurrentTime(e.currentTarget.currentTime)}
        onLoadedMetadata={(e) => setDuration(e.currentTarget.duration)}
        onEnded={() => setIsPlaying(false)}
        onPause={() => setIsPlaying(false)}
        onPlay={() => setIsPlaying(true)}
      />

      <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div className="flex items-center gap-2 min-w-0">
          <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-xl bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
            <Headphones className="h-4 w-4" />
          </span>
          <div className="min-w-0">
            <div className="text-xs font-bold text-emerald-200 truncate">
              Áudio-Aula · Professor Antonio (Voz Neural)
            </div>
            <div className="text-[11px] text-slate-400 truncate">{title}</div>
          </div>
        </div>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={cycleSpeed}
            title="Velocidade da narração"
            className="rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-[11px] font-bold text-amber-300 hover:border-amber-400/60"
          >
            {speed}x
          </button>
          <a
            href={src}
            download={`${sectionId}.mp3`}
            title="Baixar áudio MP3 para ouvir offline"
            className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-[11px] font-medium text-slate-300 hover:border-emerald-400/50 hover:text-emerald-200"
          >
            <Download className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">MP3</span>
          </a>
        </div>
      </div>

      {/* Controls + Seek */}
      <div className="flex items-center gap-2.5 sm:gap-3">
        <button
          type="button"
          onClick={() => skip(-15)}
          title="Voltar 15 segundos"
          className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl border border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-500 hover:text-white"
        >
          <RotateCcw className="h-3.5 w-3.5" />
        </button>

        <button
          type="button"
          onClick={togglePlay}
          aria-label={isPlaying ? 'Pausar áudio-aula' : 'Reproduzir áudio-aula'}
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-emerald-500 text-slate-950 shadow-lg shadow-emerald-500/20 transition hover:bg-emerald-400"
        >
          {isPlaying ? (
            <Pause className="h-5 w-5 fill-current" />
          ) : (
            <Play className="h-5 w-5 fill-current translate-x-0.5" />
          )}
        </button>

        <button
          type="button"
          onClick={() => skip(15)}
          title="Avançar 15 segundos"
          className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl border border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-500 hover:text-white"
        >
          <RotateCw className="h-3.5 w-3.5" />
        </button>

        <div className="flex-1 flex items-center gap-2 min-w-0">
          <span className="w-10 text-right font-mono text-[11px] text-slate-300 shrink-0">
            {formatTime(currentTime)}
          </span>
          <input
            type="range"
            min={0}
            max={duration || 100}
            step={0.5}
            value={currentTime}
            onChange={handleSeek}
            aria-label="Progresso da áudio-aula"
            className="h-1.5 flex-1 cursor-pointer appearance-none rounded-full bg-slate-800 accent-emerald-400"
          />
          <span className="w-10 font-mono text-[11px] text-slate-400 shrink-0">
            {formatTime(duration)}
          </span>
        </div>
      </div>
    </div>
  );
};

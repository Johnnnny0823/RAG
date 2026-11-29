import { useEffect, useState } from "react";

export function ResearchProgress({ label, name = label, progress, seconds = 30 }: {
  label: string;
  name?: string;
  progress?: { value: number; max: number; detail: string };
  seconds?: number;
}) {
  const [elapsed, setElapsed] = useState(0);
  const estimated = !progress;
  useEffect(() => {
    if (!estimated) return;
    const started = Date.now();
    const interval = window.setInterval(() => setElapsed(Math.floor((Date.now() - started) / 1000)), 500);
    return () => window.clearInterval(interval);
  }, [estimated]);
  const estimate = Math.min(85, 5 + Math.round(elapsed * 80 / seconds));
  return <div className="mt-3 rounded-lg border border-teal-300 bg-teal-50 p-3 text-teal-950">
    <p className="font-semibold" role="status">{label}{progress ? ` · ${progress.detail}` : ""}</p>
    <progress className="mt-2 block h-2 w-full accent-teal-800" aria-label={name} value={progress?.value ?? estimate} max={progress?.max ?? 100} />
    {estimated && <p className="mt-2 text-sm">等待估計 {estimate}% · 已等候 {elapsed} 秒
      {estimate === 85 ? " · 仍在等待服務回傳結果" : ""}</p>}
  </div>;
}

import React, { useState, useCallback } from 'react';
import { Shield, Zap, Brain, AlertTriangle, CheckCircle, XCircle, UploadCloud, Link2, Type } from 'lucide-react';

// --- TYPES ---
interface HeatmapItem { text: string; score: number; }
interface ApiResult {
  score: number; status: string;
  ai_probability: number; ai_status: string;
  heatmap: HeatmapItem[];
}

const API_URL = 'http://localhost:8000';

// ── Circular Similarity Gauge ──────────────────────────────────────────────
function Gauge({ value }: { value: number }) {
  const R = 70, C = 2 * Math.PI * R;
  const pct = Math.min(Math.max(value, 0), 1);
  const offset = C * (1 - pct);

  const color =
    pct >= 0.7 ? '#ef4444' :
    pct >= 0.4 ? '#f97316' :
                 '#22c55e';

  return (
    <div className="flex flex-col items-center gap-2">
      <svg width="180" height="180" viewBox="0 0 180 180">
        {/* Track */}
        <circle cx="90" cy="90" r={R} fill="none" stroke="#1f2937" strokeWidth="14" />
        {/* Progress */}
        <circle
          cx="90" cy="90" r={R} fill="none"
          stroke={color} strokeWidth="14"
          strokeLinecap="round"
          strokeDasharray={C}
          strokeDashoffset={offset}
          className="gauge-progress"
          style={{ filter: `drop-shadow(0 0 8px ${color}88)` }}
        />
        {/* Label */}
        <text x="90" y="85" textAnchor="middle" className="fill-white" fontSize="26" fontWeight="700">
          {Math.round(pct * 100)}%
        </text>
        <text x="90" y="108" textAnchor="middle" fill="#9ca3af" fontSize="12">
          Similarity
        </text>
      </svg>
    </div>
  );
}

// ── Heatmap Text Display ───────────────────────────────────────────────────
function HeatmapDisplay({ items }: { items: HeatmapItem[] }) {
  const getClass = (s: number) => {
    if (s >= 0.75) return 'heatmap-high';
    if (s >= 0.45) return 'heatmap-med';
    if (s >= 0.25) return 'heatmap-low';
    return 'heatmap-none';
  };
  const getTitle = (s: number) => {
    if (s >= 0.75) return `Direct Copy (${Math.round(s * 100)}%)`;
    if (s >= 0.45) return `Paraphrased (${Math.round(s * 100)}%)`;
    if (s >= 0.25) return `Mild Similarity (${Math.round(s * 100)}%)`;
    return `Original (${Math.round(s * 100)}%)`;
  };
  return (
    <div className="text-sm leading-7 text-gray-200 font-mono whitespace-pre-wrap">
      {items.map((item, i) => (
        <span key={i} className={getClass(item.score)} title={getTitle(item.score)}>
          {item.text}{' '}
        </span>
      ))}
    </div>
  );
}

// ── AI Probability Bar ─────────────────────────────────────────────────────
function AiBar({ value, label }: { value: number; label: string }) {
  const pct = Math.round(value * 100);
  const color = value >= 0.65 ? 'bg-red-500' : value >= 0.4 ? 'bg-orange-400' : 'bg-green-500';
  const icon = value >= 0.65 ? <Brain className="w-4 h-4 text-red-400" /> : <CheckCircle className="w-4 h-4 text-green-400" />;
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between text-sm">
        <div className="flex items-center gap-1.5 text-gray-300 font-medium">{icon} AI Probability</div>
        <span className="text-white font-bold">{pct}%</span>
      </div>
      <div className="h-2.5 bg-gray-800 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-1000 ${color}`}
          style={{ width: `${pct}%` }}
        />
      </div>
      <p className="text-xs text-gray-400 italic">{label}</p>
    </div>
  );
}

// ── Status Badge ───────────────────────────────────────────────────────────
function StatusBadge({ status }: { status: string }) {
  const cfg: Record<string, { cls: string; icon: React.ReactNode }> = {
    High:   { cls: 'bg-red-900/50 text-red-300 border border-red-700',    icon: <XCircle className="w-3.5 h-3.5" /> },
    Medium: { cls: 'bg-orange-900/50 text-orange-300 border border-orange-700', icon: <AlertTriangle className="w-3.5 h-3.5" /> },
    Low:    { cls: 'bg-green-900/50 text-green-300 border border-green-700',  icon: <CheckCircle className="w-3.5 h-3.5" /> },
  };
  const { cls, icon } = cfg[status] ?? cfg['Low'];
  return (
    <span className={`label-badge flex items-center gap-1 ${cls}`}>
      {icon} {status} Similarity
    </span>
  );
}

// ── Input Mode Selector ────────────────────────────────────────────────────
type InputMode = 'text' | 'file' | 'url';
interface TextInputPanelProps {
  label: string;
  value: string;
  onChange: (v: string) => void;
  heatmapItems?: HeatmapItem[];
  showHeatmap?: boolean;
}
function TextInputPanel({ label, value, onChange, heatmapItems, showHeatmap }: TextInputPanelProps) {
  const [mode, setMode] = useState<InputMode>('text');
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);

  const modes: { key: InputMode; icon: React.ReactNode; title: string }[] = [
    { key: 'text', icon: <Type className="w-3.5 h-3.5" />, title: 'Paste Text' },
    { key: 'file', icon: <UploadCloud className="w-3.5 h-3.5" />, title: 'Upload File' },
    { key: 'url',  icon: <Link2 className="w-3.5 h-3.5" />,  title: 'Web URL' },
  ];

  const handleFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch(`${API_URL}/upload-file`, {
        method: 'POST',
        body: formData,
      });
      if (res.ok) {
        const d = await res.json();
        onChange(d.text);
      } else {
        onChange(`[Error parsing file: ${file.name}]`);
      }
    } catch {
      onChange(`[Error uploading: ${file.name}]`);
    }
    setLoading(false);
  };

  const handleUrl = async () => {
    if (!url) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/fetch-url?url=${encodeURIComponent(url)}`);
      if (res.ok) { const d = await res.json(); onChange(d.text); }
      else { onChange(`[Could not fetch URL: ${url}]`); }
    } catch {
      onChange(`[Error fetching: ${url}]`);
    }
    setLoading(false);
  };

  return (
    <div className="glass-panel p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-gray-200 text-sm uppercase tracking-widest">{label}</h3>
        <div className="flex gap-1 bg-gray-800 rounded-lg p-1">
          {modes.map(m => (
            <button
              key={m.key}
              onClick={() => setMode(m.key)}
              title={m.title}
              className={`flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium transition-all
                ${mode === m.key ? 'bg-blue-600 text-white shadow-md' : 'text-gray-400 hover:text-gray-200'}`}
            >
              {m.icon} {m.title}
            </button>
          ))}
        </div>
      </div>

      {mode === 'text' && (
        <div className="relative">
          {showHeatmap && heatmapItems && heatmapItems.length > 0 ? (
            <div className="w-full h-64 bg-gray-950 border border-gray-700 rounded-xl p-4 overflow-auto">
              <HeatmapDisplay items={heatmapItems} />
            </div>
          ) : (
            <textarea
              className="text-editor"
              placeholder="Paste your text here..."
              value={value}
              onChange={e => onChange(e.target.value)}
            />
          )}
          {value && <span className="absolute bottom-3 right-3 text-xs text-gray-600">{value.length} chars</span>}
        </div>
      )}

      {mode === 'file' && (
        <label className="flex flex-col items-center justify-center h-64 border-2 border-dashed border-gray-700
                          rounded-xl cursor-pointer hover:border-blue-500 transition-all group">
          <UploadCloud className="w-10 h-10 text-gray-600 group-hover:text-blue-500 mb-2 transition-colors" />
          <span className="text-sm text-gray-500 group-hover:text-gray-300 transition-colors">
            Click to upload <span className="text-blue-400">PDF, DOCX, TXT</span>
          </span>
          {value && <span className="mt-2 text-xs text-green-400">✓ {value.length} chars loaded</span>}
          <input type="file" className="hidden" accept=".txt,.pdf,.docx" onChange={handleFile} disabled={loading} />
        </label>
      )}

      {mode === 'url' && (
        <div className="flex flex-col gap-3 h-64 justify-center items-center">
          <div className="w-full flex gap-2">
            <input
              className="flex-1 bg-gray-950 border border-gray-700 rounded-xl px-4 py-3 text-sm text-gray-200
                         placeholder-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
              placeholder="https://en.wikipedia.org/wiki/..."
              value={url}
              onChange={e => setUrl(e.target.value)}
            />
            <button
              onClick={handleUrl}
              disabled={loading}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-semibold rounded-xl
                         transition-all disabled:opacity-50 flex items-center gap-2"
            >
              {loading ? <span className="animate-spin">⟳</span> : <Link2 className="w-4 h-4" />}
              Fetch
            </button>
          </div>
          {value && (
            <div className="w-full bg-gray-950 border border-gray-700 rounded-xl p-4 h-44 overflow-auto">
              <p className="text-xs text-gray-400 truncate">{value.slice(0, 400)}…</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ── Legend ─────────────────────────────────────────────────────────────────
function HeatmapLegend() {
  return (
    <div className="flex items-center gap-4 text-xs text-gray-400">
      <span className="font-semibold text-gray-300">Heatmap:</span>
      {[
        { cls: 'heatmap-high', label: 'Direct Copy (≥75%)' },
        { cls: 'heatmap-med',  label: 'Paraphrased (≥45%)' },
        { cls: 'heatmap-low',  label: 'Mild (≥25%)' },
      ].map(l => (
        <span key={l.cls} className={`${l.cls} px-2 py-0.5 rounded`}>{l.label}</span>
      ))}
    </div>
  );
}

// ── MAIN APP ───────────────────────────────────────────────────────────────
export default function App() {
  const [refText, setRefText] = useState('');
  const [susText, setSusText] = useState('');
  const [result, setResult] = useState<ApiResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Auto-analysis debounce ref
  const debounceRef = React.useRef<NodeJS.Timeout>();

  const analyze = useCallback(async () => {
    if (!refText.trim() || !susText.trim()) return;
    setLoading(true); setError(''); setResult(null);
    try {
      const res = await fetch(`${API_URL}/check`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text1: refText, text2: susText }),
      });
      if (!res.ok) throw new Error(`Backend returned ${res.status}`);
      setResult(await res.json());
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Connection failed. Is the backend running?');
    }
    setLoading(false);
  }, [refText, susText]);

  // Reactive auto-analyze effect
  React.useEffect(() => {
    if (!refText.trim() || !susText.trim()) return;
    
    // Clear existing timer
    if (debounceRef.current) clearTimeout(debounceRef.current);
    
    // Set new timer to auto-analyze after 1.5 seconds of no typing
    debounceRef.current = setTimeout(() => {
      analyze();
    }, 1500);

    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, [refText, susText, analyze]);

  const clear = () => { setRefText(''); setSusText(''); setResult(null); setError(''); };

  return (
    <div className="min-h-screen bg-gray-950 text-white px-6 py-8">
      {/* Header */}
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-blue-600 rounded-xl shadow-lg shadow-blue-900/50">
              <Shield className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white tracking-tight">Antigravity AI Guard</h1>
              <p className="text-xs text-gray-500 mt-0.5">Advanced Plagiarism & AI Content Detection</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse-slow" />
            <span className="text-xs text-gray-400">MiniLM-L6-v2 · Ready</span>
          </div>
        </div>

        {/* Editors */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-5">
          <TextInputPanel label="Reference Document" value={refText} onChange={setRefText} />
          <TextInputPanel
            label="Suspicious Document"
            value={susText}
            onChange={setSusText}
            heatmapItems={result?.heatmap}
            showHeatmap={!!result}
          />
        </div>

        {/* Heatmap Legend */}
        {result && (
          <div className="mb-4">
            <HeatmapLegend />
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-3 mb-6">
          <button
            onClick={analyze}
            disabled={loading || !refText.trim() || !susText.trim()}
            className="flex-1 flex items-center justify-center gap-2 py-3.5 bg-blue-600 hover:bg-blue-700
                       disabled:opacity-40 disabled:cursor-not-allowed text-white font-bold rounded-xl
                       transition-all shadow-lg shadow-blue-900/30 text-sm opacity-90 hidden"
          >
            {loading ? (
              <><span className="animate-spin text-lg">⟳</span> Analyzing…</>
            ) : (
              <><Zap className="w-5 h-5" /> Analyze Semantic Integrity</>
            )}
          </button>
          <button
            onClick={clear}
            className="px-6 py-3.5 border border-gray-700 hover:border-gray-500 text-gray-400
                       hover:text-gray-200 rounded-xl transition-all text-sm font-medium"
          >
            Clear
          </button>
        </div>

        {/* Error */}
        {error && (
          <div className="mb-5 glass-panel p-4 border-red-700/50 text-red-300 flex items-start gap-3">
            <AlertTriangle className="w-5 h-5 mt-0.5 shrink-0 text-red-400" />
            <div>
              <p className="font-semibold">Connection Error</p>
              <p className="text-sm text-red-400 mt-0.5">{error}</p>
              <p className="text-xs text-gray-500 mt-1">Make sure the backend is running: <code className="text-blue-400">python app.py</code></p>
            </div>
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
            {/* Gauge */}
            <div className="glass-panel p-6 flex flex-col items-center gap-4">
              <Gauge value={result.score} />
              <StatusBadge status={result.status} />
              <div className="text-center">
                {result.status === 'High' && <p className="text-xs text-red-400">🚨 Plagiarism highly likely</p>}
                {result.status === 'Medium' && <p className="text-xs text-orange-400">⚠️ Possible paraphrasing detected</p>}
                {result.status === 'Low' && <p className="text-xs text-green-400">✅ Texts appear largely unique</p>}
              </div>
            </div>

            {/* AI Probability + Stats */}
            <div className="lg:col-span-2 glass-panel p-6 flex flex-col gap-6 justify-center">
              <AiBar value={result.ai_probability} label={result.ai_status} />

              <div className="grid grid-cols-3 gap-4">
                {[
                  { label: 'Similarity Score', value: `${(result.score * 100).toFixed(1)}%` },
                  { label: 'AI Probability',   value: `${(result.ai_probability * 100).toFixed(1)}%` },
                  { label: 'Sentences Analyzed', value: result.heatmap.length },
                ].map(stat => (
                  <div key={stat.label} className="bg-gray-800/60 rounded-xl p-4 text-center">
                    <p className="text-2xl font-bold text-white">{stat.value}</p>
                    <p className="text-xs text-gray-500 mt-1">{stat.label}</p>
                  </div>
                ))}
              </div>

              {/* Heatmap Breakdown */}
              {result.heatmap.length > 0 && (
                <div className="bg-gray-800/40 rounded-xl p-4">
                  <p className="text-xs text-gray-400 uppercase tracking-widest mb-3 font-semibold">Sentence Breakdown</p>
                  <div className="flex flex-col gap-1.5 max-h-36 overflow-y-auto">
                    {result.heatmap.map((item, i) => (
                      <div key={i} className="flex items-center gap-3">
                        <div
                          className="h-1.5 rounded-full shrink-0"
                          style={{
                            width: `${Math.round(item.score * 100)}%`,
                            background: item.score >= 0.75 ? '#ef4444' : item.score >= 0.45 ? '#f97316' : '#22c55e',
                            minWidth: '4px',
                          }}
                        />
                        <p className="text-xs text-gray-400 truncate flex-1">{item.text.slice(0, 80)}{item.text.length > 80 ? '…' : ''}</p>
                        <span className="text-xs text-gray-500 shrink-0">{Math.round(item.score * 100)}%</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Empty state */}
        {!result && !loading && !error && (
          <div className="glass-panel p-12 flex flex-col items-center text-center gap-3 text-gray-600">
            <Shield className="w-12 h-12 text-gray-700" />
            <p className="font-semibold text-gray-500">Results will appear here automatically</p>
            <p className="text-sm">Provide both documents and the analysis will start.</p>
          </div>
        )}
      </div>
    </div>
  );
}

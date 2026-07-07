import React, { useState } from 'react';
import { AlertCircle, AlertTriangle, Info, CheckCircle2, ChevronDown, ChevronUp, Lightbulb, Code } from 'lucide-react';

export default function Sidebar({ diagnostics, activeLine, onSelectIssue }) {
  const [expandedCard, setExpandedCard] = useState(null);

  const getSeverityStyles = (severity) => {
    switch (severity) {
      case 'ERROR':
        return {
          icon: <AlertCircle className="w-5 h-5 text-rose-400" />,
          bg: 'bg-rose-500/10 border-rose-500/20 hover:border-rose-500/40',
          badge: 'bg-rose-500/20 text-rose-400 border border-rose-500/30',
          text: 'text-rose-200'
        };
      case 'WARNING':
        return {
          icon: <AlertTriangle className="w-5 h-5 text-amber-400" />,
          bg: 'bg-amber-500/10 border-amber-500/20 hover:border-amber-500/40',
          badge: 'bg-amber-500/20 text-amber-400 border border-amber-500/30',
          text: 'text-amber-200'
        };
      default:
        return {
          icon: <Info className="w-5 h-5 text-blue-400" />,
          bg: 'bg-blue-500/10 border-blue-500/20 hover:border-blue-500/40',
          badge: 'bg-blue-500/20 text-blue-400 border border-blue-500/30',
          text: 'text-blue-200'
        };
    }
  };

  const hasSyntaxError = diagnostics.some(i => i.rule_id === 'JAVA_SYNTAX_ERROR');

  return (
    <div className="w-full h-full flex flex-col bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-2xl">
      {/* Header */}
      <div className="px-5 py-4 border-b border-slate-800 bg-slate-950 flex items-center justify-between flex-shrink-0">
        <div className="flex items-center gap-2.5">
          <Code className="w-5 h-5 text-cyan-400" />
          <h2 className="font-semibold text-slate-200 text-sm tracking-wide">STATIC CODE CRITIC</h2>
        </div>
        <span className="text-xs px-2.5 py-1 rounded-full font-semibold bg-cyan-950 text-cyan-400 border border-cyan-800/50">
          {diagnostics.length} {diagnostics.length === 1 ? 'Issue' : 'Issues'} Found
        </span>
      </div>

      {/* Main Issue Panel */}
      <div className="flex-grow overflow-y-auto p-4 space-y-3">
        {diagnostics.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center p-6 space-y-4">
            <div className="w-16 h-16 rounded-full bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center">
              <CheckCircle2 className="w-8 h-8 text-emerald-400" />
            </div>
            <div>
              <h3 className="font-semibold text-emerald-400 text-sm">No Bottlenecks Found</h3>
              <p className="text-xs text-slate-400 mt-1 max-w-[250px]">
                Your Java source compiles cleanly and passes all local performance heuristics.
              </p>
            </div>
          </div>
        ) : (
          diagnostics.map((issue, idx) => {
            const styles = getSeverityStyles(issue.severity);
            const isExpanded = expandedCard === idx;
            const isSelected = activeLine === issue.line;

            return (
              <div
                key={idx}
                className={`transition-all duration-200 border rounded-xl overflow-hidden cursor-pointer ${styles.bg} ${
                  isSelected ? 'ring-2 ring-cyan-500/50 scale-[0.99]' : ''
                }`}
                onClick={() => {
                  onSelectIssue(issue.line);
                  setExpandedCard(isExpanded ? null : idx);
                }}
              >
                {/* Header Card */}
                <div className="p-4 flex gap-3 items-start select-none">
                  <div className="mt-0.5">{styles.icon}</div>
                  <div className="flex-grow">
                    <div className="flex items-center justify-between gap-2">
                      <span className={`text-xs px-2 py-0.5 rounded font-medium ${styles.badge}`}>
                        {issue.severity}
                      </span>
                      <span className="text-slate-500 text-[11px] font-semibold">
                        LINE {issue.line}:{issue.column}
                      </span>
                    </div>
                    <h3 className="font-semibold text-sm text-slate-200 mt-2 line-clamp-2">
                      {issue.title}
                    </h3>
                  </div>
                  <div className="text-slate-500 mt-1">
                    {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                  </div>
                </div>

                {/* Expanded Educational Guidelines & Fixes */}
                {isExpanded && (
                  <div className="px-4 pb-4 border-t border-slate-800/60 bg-slate-950/40 text-xs space-y-4 pt-3 transition-all duration-300">
                    <div className="text-slate-300 leading-relaxed font-sans">
                      {issue.description}
                    </div>

                    {issue.suggested_fix && (
                      <div className="flex items-start gap-2 bg-cyan-950/30 border border-cyan-900/30 rounded-lg p-3">
                        <Lightbulb className="w-4 h-4 text-cyan-400 mt-0.5 flex-shrink-0" />
                        <div>
                          <h4 className="font-semibold text-cyan-400 text-xs uppercase tracking-wider mb-1">
                            Actionable Suggestion
                          </h4>
                          <p className="text-cyan-200/90 leading-relaxed">
                            {issue.suggested_fix}
                          </p>
                        </div>
                      </div>
                    )}

                    {/* Comparison Block */}
                    {!hasSyntaxError && (issue.example_bad || issue.example_good) && (
                      <div className="space-y-3 pt-2">
                        {issue.example_bad && (
                          <div>
                            <div className="text-[10px] uppercase font-bold text-rose-400/80 tracking-widest mb-1.5 flex items-center gap-1">
                              <span>Inefficient Implementation</span>
                            </div>
                            <pre className="bg-rose-950/20 border border-rose-950/50 p-2.5 rounded-lg font-mono text-[11px] text-rose-300/80 overflow-x-auto whitespace-pre">
                              {issue.example_bad}
                            </pre>
                          </div>
                        )}
                        {issue.example_good && (
                          <div>
                            <div className="text-[10px] uppercase font-bold text-emerald-400/80 tracking-widest mb-1.5 flex items-center gap-1">
                              <span>Optimized Code Pattern</span>
                            </div>
                            <pre className="bg-emerald-950/20 border border-emerald-950/50 p-2.5 rounded-lg font-mono text-[11px] text-emerald-300/90 overflow-x-auto whitespace-pre">
                              {issue.example_good}
                            </pre>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

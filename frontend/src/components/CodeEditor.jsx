import React, { useRef, useEffect } from 'react';
import Editor from '@monaco-editor/react';

export default function CodeEditor({ code, onChange, diagnostics }) {
  const editorRef = useRef(null);
  const monacoRef = useRef(null);

  const handleEditorDidMount = (editor, monaco) => {
    editorRef.current = editor;
    monacoRef.current = monaco;
  };

  useEffect(() => {
    if (!editorRef.current || !monacoRef.current) return;

    const editor = editorRef.current;
    const monaco = monacoRef.current;
    const model = editor.getModel();

    if (!model) return;

    const markers = diagnostics.map(issue => {
      const severityMap = {
        'ERROR': monaco.MarkerSeverity.Error,
        'WARNING': monaco.MarkerSeverity.Warning,
        'INFO': monaco.MarkerSeverity.Info
      };

      const startCol = issue.column || 1;
      const lineContent = model.getLineContent(issue.line);
      const endCol = lineContent ? Math.max(lineContent.length + 1, startCol + 1) : startCol + 10;

      return {
        startLineNumber: issue.line,
        startColumn: startCol,
        endLineNumber: issue.line,
        endColumn: endCol,
        message: `${issue.title}\n\n${issue.description}`,
        severity: severityMap[issue.severity] || monaco.MarkerSeverity.Warning,
        source: 'CodeCompass Critic'
      };
    });

    monaco.editor.setModelMarkers(model, 'owner', markers);
  }, [diagnostics]);

  return (
    <div className="w-full h-full rounded-xl border border-slate-800 overflow-hidden shadow-2xl bg-[#1e1e1e] flex flex-col">
      <div className="flex items-center justify-between px-4 py-2 border-b border-slate-800 bg-slate-900 flex-shrink-0">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-red-500/80"></div>
          <div className="w-3 h-3 rounded-full bg-yellow-500/80"></div>
          <div className="w-3 h-3 rounded-full bg-green-500/80"></div>
          <span className="ml-2 text-xs font-semibold tracking-wider uppercase text-slate-400">Solution.java</span>
        </div>
        <span className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">JAVA SE</span>
      </div>
      <div className="flex-grow w-full">
        <Editor
          height="100%"
          defaultLanguage="java"
          theme="vs-dark"
          value={code}
          onChange={onChange}
          onMount={handleEditorDidMount}
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            fontFamily: "'Fira Code', 'Courier New', monospace",
            lineNumbers: 'on',
            scrollBeyondLastLine: false,
            automaticLayout: true,
            cursorBlinking: 'smooth',
            cursorSmoothCaretAnimation: 'on',
            padding: { top: 12, bottom: 12 }
          }}
        />
      </div>
    </div>
  );
}

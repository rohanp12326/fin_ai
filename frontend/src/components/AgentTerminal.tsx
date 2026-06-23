"use client";
import { useEffect, useRef, useState } from "react";

export type AgentEvent =
  | { type: "step"; step_num: number; thought: string; tool: string; status: "running" | "ok" | "error"; duration_ms?: number }
  | { type: "tool_output"; tool: string; summary: string }
  | { type: "info"; message: string }
  | { type: "warning"; message: string }
  | { type: "complete"; model_run_id: string; total_steps: number }
  | { type: "failed"; reason: string; step: number }
  | { type: "cancelled" }
  | { type: "ping" }
  | { type: "error"; message: string };

interface AgentTerminalProps {
  sessionId: string;
  onComplete: (modelRunId: string) => void;
  onFailed: (reason: string) => void;
}

const TOOL_ICONS: Record<string, string> = {
  list_dir: "📁",
  read_file: "📄",
  write_file: "✏️",
  find_files: "🔍",
  grep_in_files: "🔎",
  get_file_info: "ℹ️",
  copy_to_workspace: "📋",
  read_binary_file_meta: "🔬",
  run_shell: "💻",
  run_python_snippet: "🐍",
  run_python_file: "▶️",
  pip_install: "📦",
  pip_list: "📋",
  create_virtualenv: "🏗️",
  detect_python_version: "🐍",
  read_requirements: "📝",
  find_entry_points: "🎯",
  inspect_pickle_object: "🔬",
  inspect_onnx_model: "🔬",
  parse_imports: "📜",
  find_class_definitions: "🏛️",
  find_function_definitions: "⚙️",
  grep_for_ml_patterns: "🤖",
  safety_scan_file: "🛡️",
  safety_scan_snippet: "🛡️",
  register_agent_model_run: "📊",
  run_governance_audit: "⚖️",
  generate_report: "📄",
  error: "❌",
};

const TOOL_COLOR: Record<string, string> = {
  safety_scan_file: "#f59e0b",
  safety_scan_snippet: "#f59e0b",
  register_agent_model_run: "#10b981",
  run_governance_audit: "#6366f1",
  generate_report: "#3b82f6",
};

interface LogLine {
  id: number;
  kind: "step" | "output" | "info" | "warning" | "complete" | "failed" | "system";
  step_num?: number;
  thought?: string;
  tool?: string;
  summary?: string;
  message?: string;
  status?: "running" | "ok" | "error";
  duration_ms?: number;
  ts: number;
}

export default function AgentTerminal({ sessionId, onComplete, onFailed }: AgentTerminalProps) {
  const [lines, setLines] = useState<LogLine[]>([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [maxSteps] = useState(25);
  const [status, setStatus] = useState<"connecting" | "running" | "complete" | "failed" | "cancelled">("connecting");
  const [blink, setBlink] = useState(true);
  const bottomRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const lineId = useRef(0);

  const addLine = (line: Omit<LogLine, "id" | "ts">) => {
    setLines((prev) => [...prev, { ...line, id: ++lineId.current, ts: Date.now() }]);
  };

  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/agent/${sessionId}`);
    wsRef.current = ws;

    ws.onopen = () => {
      setStatus("running");
      addLine({ kind: "system", message: `Connected to agent session ${sessionId}` });
    };

    ws.onmessage = (evt) => {
      let event: AgentEvent;
      try {
        event = JSON.parse(evt.data);
      } catch {
        return;
      }

      if (event.type === "ping") return;

      if (event.type === "step") {
        setCurrentStep(event.step_num);
        addLine({
          kind: "step",
          step_num: event.step_num,
          thought: event.thought,
          tool: event.tool,
          status: event.status,
          duration_ms: event.duration_ms,
        });
      } else if (event.type === "tool_output") {
        addLine({ kind: "output", tool: event.tool, summary: event.summary });
      } else if (event.type === "info") {
        addLine({ kind: "info", message: event.message });
      } else if (event.type === "warning") {
        addLine({ kind: "warning", message: event.message });
      } else if (event.type === "complete") {
        setStatus("complete");
        addLine({ kind: "complete", message: `Audit complete! model_run_id: ${event.model_run_id}` });
        setTimeout(() => onComplete(event.model_run_id), 1200);
      } else if (event.type === "failed") {
        setStatus("failed");
        addLine({ kind: "failed", message: event.reason });
        onFailed(event.reason);
      } else if (event.type === "cancelled") {
        setStatus("cancelled");
        addLine({ kind: "system", message: "Session cancelled." });
      } else if (event.type === "error") {
        addLine({ kind: "warning", message: (event as any).message });
      }
    };

    ws.onerror = () => {
      addLine({ kind: "warning", message: "WebSocket connection error. Retrying via polling..." });
    };

    ws.onclose = () => {
      if (status === "running") {
        addLine({ kind: "system", message: "Connection closed." });
      }
    };

    // Blink cursor
    const blinkInterval = setInterval(() => setBlink((b) => !b), 600);

    return () => {
      ws.close();
      clearInterval(blinkInterval);
    };
  }, [sessionId]);

  // Auto-scroll
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [lines]);

  const progressPct = Math.min((currentStep / maxSteps) * 100, 100);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 0 }}>
      {/* Header bar */}
      <div
        style={{
          background: "#0a0f1a",
          borderRadius: "12px 12px 0 0",
          border: "1px solid rgba(255,255,255,0.08)",
          borderBottom: "none",
          padding: "12px 20px",
          display: "flex",
          alignItems: "center",
          gap: 12,
        }}
      >
        {/* Traffic lights */}
        <div style={{ display: "flex", gap: 6 }}>
          <div style={{ width: 12, height: 12, borderRadius: "50%", background: "#ff5f57" }} />
          <div style={{ width: 12, height: 12, borderRadius: "50%", background: "#febc2e" }} />
          <div style={{ width: 12, height: 12, borderRadius: "50%", background: "#28c840" }} />
        </div>
        <span style={{ fontSize: 12, color: "rgba(255,255,255,0.4)", fontFamily: "monospace", flex: 1, textAlign: "center" }}>
          FinAI Guard Agent — {sessionId}
        </span>
        {/* Status badge */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 6,
            background: status === "running" ? "rgba(59,130,246,0.15)" : status === "complete" ? "rgba(16,185,129,0.15)" : "rgba(239,68,68,0.15)",
            border: `1px solid ${status === "running" ? "rgba(59,130,246,0.3)" : status === "complete" ? "rgba(16,185,129,0.3)" : "rgba(239,68,68,0.3)"}`,
            borderRadius: 20,
            padding: "3px 10px",
            fontSize: 11,
            fontWeight: 600,
            color: status === "running" ? "#93c5fd" : status === "complete" ? "#6ee7b7" : "#fca5a5",
          }}
        >
          <div
            style={{
              width: 7,
              height: 7,
              borderRadius: "50%",
              background: status === "running" ? "#3b82f6" : status === "complete" ? "#10b981" : "#ef4444",
              animation: status === "running" ? "pulse 1.2s infinite" : "none",
            }}
          />
          {status === "running" ? `Step ${currentStep}/${maxSteps}` : status.toUpperCase()}
        </div>
      </div>

      {/* Progress bar */}
      <div style={{ background: "#0a0f1a", height: 3, borderLeft: "1px solid rgba(255,255,255,0.08)", borderRight: "1px solid rgba(255,255,255,0.08)" }}>
        <div
          style={{
            height: "100%",
            width: `${progressPct}%`,
            background: status === "complete" ? "#10b981" : "linear-gradient(90deg, #3b82f6, #6366f1)",
            transition: "width 0.5s ease",
          }}
        />
      </div>

      {/* Terminal body */}
      <div
        style={{
          background: "#0a0f1a",
          borderRadius: "0 0 12px 12px",
          border: "1px solid rgba(255,255,255,0.08)",
          borderTop: "none",
          padding: "16px 20px",
          minHeight: 400,
          maxHeight: 520,
          overflowY: "auto",
          fontFamily: "'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace",
          fontSize: 13,
          lineHeight: 1.7,
        }}
      >
        {lines.map((line) => (
          <TerminalLine key={line.id} line={line} />
        ))}

        {/* Blinking cursor */}
        {status === "running" && (
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 4 }}>
            <span style={{ color: "#6ee7b7" }}>❯</span>
            <span
              style={{
                display: "inline-block",
                width: 8,
                height: 16,
                background: "#6ee7b7",
                opacity: blink ? 1 : 0,
                transition: "opacity 0.1s",
              }}
            />
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.3; }
        }
      `}</style>
    </div>
  );
}

function TerminalLine({ line }: { line: LogLine }) {
  if (line.kind === "system") {
    return (
      <div style={{ color: "rgba(255,255,255,0.25)", fontSize: 11, marginBottom: 4 }}>
        — {line.message}
      </div>
    );
  }

  if (line.kind === "info") {
    return (
      <div style={{ color: "#93c5fd", marginBottom: 4, display: "flex", gap: 8, alignItems: "flex-start" }}>
        <span style={{ opacity: 0.6, flexShrink: 0 }}>›</span>
        <span>{line.message}</span>
      </div>
    );
  }

  if (line.kind === "warning") {
    return (
      <div
        style={{
          color: "#fbbf24",
          marginBottom: 6,
          padding: "6px 10px",
          background: "rgba(251,191,36,0.06)",
          borderRadius: 6,
          borderLeft: "2px solid #fbbf24",
          display: "flex",
          gap: 8,
          alignItems: "flex-start",
        }}
      >
        <span style={{ flexShrink: 0 }}>⚠</span>
        <span style={{ fontSize: 12 }}>{line.message}</span>
      </div>
    );
  }

  if (line.kind === "step") {
    const icon = TOOL_ICONS[line.tool || ""] || "⚙️";
    const color = TOOL_COLOR[line.tool || ""] || (line.status === "error" ? "#ef4444" : line.status === "ok" ? "rgba(255,255,255,0.7)" : "#93c5fd");
    const statusIcon = line.status === "ok" ? "✓" : line.status === "error" ? "✗" : "⟳";
    const statusColor = line.status === "ok" ? "#10b981" : line.status === "error" ? "#ef4444" : "#60a5fa";

    return (
      <div style={{ marginBottom: 2, display: "flex", gap: 10, alignItems: "flex-start" }}>
        <span style={{ color: "rgba(255,255,255,0.2)", fontSize: 11, flexShrink: 0, paddingTop: 2 }}>
          [{String(line.step_num).padStart(2, "0")}]
        </span>
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span style={{ color: statusColor, fontSize: 12, flexShrink: 0 }}>{statusIcon}</span>
            <span style={{ color, fontWeight: 600, fontSize: 12 }}>
              {icon} {line.tool}
            </span>
            {line.duration_ms && line.status === "ok" && (
              <span style={{ color: "rgba(255,255,255,0.2)", fontSize: 10, marginLeft: "auto" }}>
                {line.duration_ms.toFixed(0)}ms
              </span>
            )}
          </div>
          {line.thought && (
            <div style={{ color: "rgba(255,255,255,0.45)", fontSize: 12, marginTop: 1, paddingLeft: 20 }}>
              {line.thought}
            </div>
          )}
        </div>
      </div>
    );
  }

  if (line.kind === "output") {
    if (!line.summary || line.summary.length < 5) return null;
    return (
      <div
        style={{
          marginBottom: 6,
          marginLeft: 32,
          padding: "4px 10px",
          background: "rgba(255,255,255,0.03)",
          borderLeft: "1px solid rgba(255,255,255,0.08)",
          borderRadius: "0 4px 4px 0",
          color: "rgba(255,255,255,0.35)",
          fontSize: 11,
          wordBreak: "break-all",
        }}
      >
        {line.summary.length > 300 ? line.summary.slice(0, 300) + "..." : line.summary}
      </div>
    );
  }

  if (line.kind === "complete") {
    return (
      <div
        style={{
          marginTop: 12,
          padding: "12px 16px",
          background: "rgba(16,185,129,0.1)",
          border: "1px solid rgba(16,185,129,0.3)",
          borderRadius: 8,
          color: "#6ee7b7",
          fontWeight: 700,
          display: "flex",
          gap: 10,
          alignItems: "center",
        }}
      >
        <span style={{ fontSize: 18 }}>✅</span>
        <span>{line.message}</span>
      </div>
    );
  }

  if (line.kind === "failed") {
    return (
      <div
        style={{
          marginTop: 12,
          padding: "12px 16px",
          background: "rgba(239,68,68,0.08)",
          border: "1px solid rgba(239,68,68,0.3)",
          borderRadius: 8,
          color: "#fca5a5",
          fontWeight: 600,
          display: "flex",
          gap: 10,
          alignItems: "flex-start",
        }}
      >
        <span style={{ fontSize: 18, flexShrink: 0 }}>❌</span>
        <div>
          <div style={{ fontWeight: 700, marginBottom: 4 }}>Audit Failed</div>
          <div style={{ fontSize: 12, opacity: 0.8 }}>{line.message}</div>
        </div>
      </div>
    );
  }

  return null;
}

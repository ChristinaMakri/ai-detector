function ScoreBar({ label, value, invert = false }) {
  const display = invert ? 1 - value : value;
  const pct = Math.round(display * 100);
  const color = pct > 66 ? "#dc2626" : pct > 33 ? "#d97706" : "#16a34a";

  return (
    <div style={{ marginBottom: 12 }}>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
        <span style={{ fontSize: 13 }}>{label}</span>
        <span style={{ fontSize: 13, fontWeight: 600, color }}>{pct}%</span>
      </div>
      <div style={{ background: "#e5e7eb", borderRadius: 4, height: 8 }}>
        <div style={{ width: `${pct}%`, background: color, borderRadius: 4, height: 8, transition: "width 0.4s" }} />
      </div>
    </div>
  );
}

export default function Results({ data }) {
  const pct = Math.round(data.ai_probability * 100);
  const verdictColor =
    data.verdict === "Likely AI-generated" ? "#dc2626"
    : data.verdict === "Uncertain" ? "#d97706"
    : "#16a34a";

  return (
    <div style={{ marginTop: 24 }}>
      <div
        style={{
          padding: 20,
          borderRadius: 8,
          border: `2px solid ${verdictColor}`,
          marginBottom: 20,
          textAlign: "center",
        }}
      >
        <div style={{ fontSize: 48, fontWeight: 700, color: verdictColor }}>{pct}%</div>
        <div style={{ fontSize: 18, color: verdictColor, fontWeight: 600 }}>{data.verdict}</div>
        <div style={{ fontSize: 13, color: "#666", marginTop: 4 }}>Confidence: {data.confidence}</div>
      </div>

      <h3 style={{ marginBottom: 12, fontSize: 15 }}>Signal Breakdown</h3>

      <ScoreBar label="Perplexity (low = AI-like)" value={data.perplexity.ai_score} />
      <ScoreBar label="Sentence length uniformity (AI-like)" value={data.heuristics.ai_signals.low_burstiness} />
      <ScoreBar label="Low lexical diversity (AI-like)" value={data.heuristics.ai_signals.low_lexical_diversity} />
      <ScoreBar label="AI cliché density" value={data.heuristics.ai_signals.cliche_density} />
      <ScoreBar label="Paragraph uniformity (AI-like)" value={data.heuristics.ai_signals.structural_uniformity} />
      <ScoreBar label="Low punctuation diversity (AI-like)" value={data.heuristics.ai_signals.low_punctuation_diversity} />

      <details style={{ marginTop: 16 }}>
        <summary style={{ cursor: "pointer", fontSize: 13, color: "#2563eb" }}>Raw scores</summary>
        <pre style={{ marginTop: 8, fontSize: 12, background: "#f3f4f6", padding: 12, borderRadius: 6, overflow: "auto" }}>
          {JSON.stringify({ perplexity: data.perplexity.raw, ...data.heuristics.raw }, null, 2)}
        </pre>
      </details>
    </div>
  );
}

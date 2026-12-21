import { useEffect, useRef, useState } from "react";
import { Spinner } from "@chakra-ui/react";
import { sendMessage } from "./api.js";

const examples = [
  ["Account access", "How do I reset my password?"],
  ["Billing", "Why was I charged twice?"],
  ["Sales", "Can I get a quote for 25 seats?"],
  ["Urgent issue", "My account was hacked. I need help now."],
];

export function Analysis({ reply }) {
  const info = reply?.debug_info;
  const article = reply?.kb_article_found;
  const score = article?.score;
  return (
    <aside className="analysis" aria-label="Inquiry analysis">
      <h2>Inquiry analysis</h2>
      {!reply ? <p>Select a completed inquiry to see its details.</p> : (
        <>
          <div className={reply.escalate ? "routing review" : "routing"}>
            <strong>{reply.escalate ? "Human review needed" : "Suggested reply ready"}</strong>
            {reply.escalation_reason && <p>{reply.escalation_reason}</p>}
            {reply.escalate && <small>No ticket has been created.</small>}
          </div>
          <dl>
            <dt>Intent</dt><dd>{reply.intent}</dd>
            <dt>Sentiment</dt><dd>{info?.sentiment ?? "Unknown"}</dd>
            <dt>Urgency</dt><dd>{info?.urgent == null ? "Unknown" : info.urgent ? "Urgent" : "Standard"}</dd>
            <dt>Classifier</dt><dd>{{ ollama: "Ollama", rules: "Fallback rules" }[info?.classifier] ?? "Unknown"}</dd>
          </dl>
          <h3>Knowledge base</h3>
          {article ? (
            <div className="source">
              <strong>{article.topic}</strong>
              {Number.isFinite(score) && <p>Cosine similarity {score.toFixed(3)}</p>}
              <details>
                <summary>View article</summary>
                <p>{article.answer}</p>
              </details>
            </div>
          ) : <p>No article attached.</p>}
        </>
      )}
    </aside>
  );
}

export default function App() {
  const [dark, setDark] = useState(false);
  const [draft, setDraft] = useState("");
  const [history, setHistory] = useState([]);
  const [selected, setSelected] = useState(null);
  const [pending, setPending] = useState("");
  const [error, setError] = useState("");
  const input = useRef(null);
  const feed = useRef(null);
  const busy = useRef(false);

  useEffect(() => {
    feed.current.scrollTop = feed.current.scrollHeight;
    if (!pending) input.current.focus();
  }, [pending, history]);

  async function submit(event) {
    event.preventDefault();
    const query = draft.trim();
    if (!query || busy.current) return;
    busy.current = true;
    setPending(query);
    setSelected(null);
    setError("");
    try {
      const reply = await sendMessage(query);
      setHistory([...history, { query, reply }]);
      setSelected(history.length);
      setDraft("");
    } catch {
      setError("No reply received. Check the backend connection. Your draft is still here.");
    } finally {
      setPending("");
      busy.current = false;
    }
  }

  function clear() {
    setHistory([]);
    setSelected(null);
    setDraft("");
    setError("");
  }

  return (
    <div className={dark ? "workspace dark" : "workspace light"}
         style={{ colorScheme: dark ? "dark" : "light", background: dark ? "#101822" : "#f5f7fa",
                  color: dark ? "#edf2f7" : "#182433", minHeight: "100dvh" }}>
      <header className="topbar">
        <strong className="brand">SupportFlow AI</strong>
        <button type="button" aria-pressed={dark} onClick={() => setDark(!dark)}>Dark mode</button>
      </header>
      <main className="dashboard">
        <section className="conversation" aria-label="Support workspace">
          <div className="section-heading">
            <h1>Customer inquiries</h1>
            <button disabled={!!pending || (!history.length && !draft)} onClick={clear}>Clear session</button>
          </div>
          <div className="feed" ref={feed} role="log" aria-label="Inquiry history">
            {!history.length && !pending && (
              <div className="welcome">
                <h2>What does your customer need?</h2>
                <p>Choose a sample or type a message to draft a reply.</p>
                <div className="examples">
                  {examples.map(([label, text]) => (
                    <button key={label} onClick={() => {
                      setDraft(text);
                      setError("");
                      input.current.focus();
                    }}>{label}</button>
                  ))}
                </div>
              </div>
            )}
            {history.map(({ query, reply }, i) => (
              <article key={i} className={selected === i ? "exchange selected" : "exchange"}>
                <div className="customer"><strong>Customer</strong><p>{query}</p></div>
                <div className="reply">
                  <strong>Suggested reply</strong>
                  <p>{reply.message}</p>
                  <button aria-pressed={selected === i} disabled={!!pending}
                          onClick={() => setSelected(i)}>
                    {reply.escalate ? "Review needed" : reply.intent} · {selected === i ? "Selected" : "View analysis"}
                  </button>
                </div>
              </article>
            ))}
            {pending && <div className="pending"><p>{pending}</p><Spinner size="sm" /> Analyzing inquiry…</div>}
          </div>
          {error && <p role="alert">{error}</p>}
          <form onSubmit={submit} className="composer">
            <label htmlFor="query">Customer message</label>
            <textarea id="query" ref={input} rows={3} maxLength={4000} required
              value={pending ? "" : draft} disabled={!!pending}
              placeholder="Enter a sample inquiry…" aria-describedby="privacy"
              onChange={event => { setDraft(event.target.value); setError(""); }}
              onKeyDown={event => {
                if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                  event.preventDefault();
                  event.currentTarget.form.requestSubmit();
                }
              }} />
            <div className="composer-actions">
              <small id="privacy">Each message is independent. Use sample data. Feature requests may be logged.</small>
              <button type="submit" disabled={!!pending || !draft.trim()}>
                {pending ? "Working…" : "Draft reply"}
              </button>
            </div>
          </form>
        </section>
        <Analysis reply={history[selected]?.reply} />
      </main>
    </div>
  );
}

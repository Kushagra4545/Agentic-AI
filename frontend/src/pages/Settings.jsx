export default function Settings({ session }) {
  return (
    <>
      <h1>Settings</h1>
      <section className="list mt-6">
        {Object.entries({
          "GitHub token": session.github ? "Configured" : "Public access only",
          "Groq API key": session.groq ? "Configured" : "Missing",
          "Language model": session.model,
          Access: "Single owner",
        }).map(([name, value]) => (
          <div className="row justify-between" key={name}>
            <strong>{name}</strong>
            <span>{value}</span>
          </div>
        ))}
      </section>
      <details className="border-t border-line pt-5">
        <summary>How to change settings</summary>
        <p className="mt-2">
          Edit <code>GITHUB_TOKEN</code>, <code>GROQ_API_KEY</code>,{" "}
          <code>LLM_MODEL</code>, <code>LLM_API_URL</code> or{" "}
          <code>ISSUEPILOT_PASSWORD</code> in the root <code>.env</code> file
          and restart FastAPI.
        </p>
      </details>
    </>
  );
}

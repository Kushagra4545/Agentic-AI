export default function Settings({ session }) {
  return (
    <>
      <h1>Settings</h1>
      <p>Configuration for this local workspace</p>
      <section className="panel mt-7">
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
      <p className="mt-5">
        Edit GITHUB_TOKEN, GROQ_API_KEY, LLM_MODEL, LLM_API_URL or
        ISSUEPILOT_PASSWORD in the root .env file and restart FastAPI to apply
        changes.
      </p>
    </>
  );
}

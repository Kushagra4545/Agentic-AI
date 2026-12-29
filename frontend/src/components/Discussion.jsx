export default function Discussion({ issue }) {
  return (
    <>
      <div className="p-6">
        <h3>Description</h3>
        <p className="whitespace-pre-wrap mt-3">
          {issue.description || "No description"}
        </p>
      </div>
      {issue.comments.map((comment, i) => (
        <div key={i} className="p-6 border-t border-slate-200">
          <strong>@{comment.author}</strong>
          <p className="whitespace-pre-wrap mt-2">{comment.body}</p>
        </div>
      ))}
    </>
  );
}

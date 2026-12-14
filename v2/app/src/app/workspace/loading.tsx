export default function Loading() {
  return (
    <section
      className="workspace-loading"
      aria-busy="true"
      role="status"
      aria-label="Loading workspace"
    >
      <span className="load-heading" />
      <span className="load-line" />
      <div className="metrics">
        {[0, 1, 2, 3].map((id) => (
          <span className="load-card" key={id} />
        ))}
      </div>
      <span className="load-card load-table" />
    </section>
  );
}

import Brand from "./Brand";

export default function Flight() {
  return (
    <div className="flight" aria-hidden="true">
      <svg width="144" height="56" viewBox="0 0 144 56">
        <path
          d="M2 45C42 50 92 9 63 6S52 76 141 16"
          fill="none"
          stroke="#b4b4b4"
          strokeWidth="1.5"
          strokeDasharray="4 5"
          strokeLinecap="round"
        />
      </svg>
      <Brand />
    </div>
  );
}

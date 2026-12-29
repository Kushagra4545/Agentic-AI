export default function Flight() {
  return (
    <svg
      aria-hidden="true"
      className="flight"
      viewBox="0 0 720 680"
      preserveAspectRatio="none"
    >
      <defs>
        <linearGradient id="sky" x2="0" y2="1">
          <stop stopColor="#172962" />
          <stop offset=".44" stopColor="#4065cf" />
          <stop offset=".72" stopColor="#95b9ff" />
          <stop offset=".84" stopColor="#ffcdb6" />
        </linearGradient>
        <linearGradient id="water" x2="0" y2="1">
          <stop stopColor="#c7d4ff" />
          <stop offset="1" stopColor="#446ce2" />
        </linearGradient>
        <linearGradient id="wing" x2="1" y2=".5">
          <stop stopColor="#e7efff" />
          <stop offset="1" stopColor="#92baff" />
        </linearGradient>
        <pattern
          id="stars"
          width="173"
          height="135"
          patternUnits="userSpaceOnUse"
        >
          <circle cx="45" cy="32" r="1.35" fill="white" opacity=".6" />
          <circle cx="145" cy="115" r=".9" fill="white" opacity=".7" />
          <circle cx="16" cy="98" r="1" fill="white" opacity=".4" />
        </pattern>
        <path
          id="pine"
          d="M0 0l-4 -2 3 -1 -6 -1 3 -3 -5 -1 6 -9 -4 1 5 -10 -2 0 4 -14 4 14 -2 0 5 10 -4 -1 6 9 -5 1 3 3 -6 1 3 1Z"
        />
      </defs>
      <path fill="url(#sky)" d="M0 0H720V680H0Z" />
      <path fill="url(#stars)" d="M0 0H720V425H0Z" />
      <g fill="white">
        {[
          [117, 236],
          [612, 273],
          [285, 370],
          [360, 130],
        ].map(([x, y]) => (
          <path
            key={x}
            transform={`translate(${x} ${y})`}
            d="M0 -7L1 -1L7 0L1 1L0 7L-1 1L-7 0L-1 -1Z"
          />
        ))}
      </g>
      <circle cx="492" cy="498" r="75" fill="#fff6dd" opacity=".35" />
      <circle cx="492" cy="498" r="49" fill="#fff8e7" />
      <path
        d="M-10 349C115 455 293 312 206 284S100 481 420 246"
        stroke="#fff"
        strokeWidth="2.5"
        strokeDasharray="8 10"
        strokeLinecap="round"
        fill="none"
        opacity=".85"
      />
      <g transform="translate(335 106) rotate(-8 135 100)">
        <path fill="#f9fcff" d="M0 88L277 0 79 120Z" />
        <path fill="#78a5fc" d="M79 120L277 0 106 198Z" />
        <path fill="#294cb5" d="M106 198L118 135 166 151Z" />
        <path fill="url(#wing)" d="M118 135L277 0 211 207Z" />
        <path fill="white" d="M118 135L277 0 129 132 211 207Z" />
      </g>
      <path
        fill="#899fed"
        d="M0 472L120 429 186 465 229 448 323 504 396 475 464 509 582 444 640 471 720 397V575H0Z"
      />
      <path
        fill="#5578d6"
        d="M0 391L48 423 91 413 184 491 247 477 369 544 478 515 519 527 643 454 720 488V588H0Z"
      />
      <path fill="url(#water)" d="M0 543H720V680H0Z" />
      <path
        fill="#3858ac"
        d="M0 454L65 484 115 477 246 547 342 562H0ZM720 448L677 479 643 485 578 527 495 546 600 552 720 549Z"
      />
      <path
        d="M350 567h165m-54 11h80m-185 15h110m-85 14h35m-141 20h127"
        stroke="#e1eaff"
        strokeWidth="2"
        opacity=".6"
      />
      {["#203f91", "#10265d"].map((color, k) => (
        <g key={color} fill={color}>
          {Array.from({ length: 121 }, (_, i) => {
            const x = i * 6;
            const y =
              515 +
              Math.min(x, 720 - x) * 0.4 +
              65 * k +
              4 * Math.sin(i * 0.12);
            return (
              <use
                key={i}
                href="#pine"
                transform={`translate(${x} ${y}) scale(${(0.6 + k) * (0.7 + 0.45 * Math.sin(i * 41))})`}
              />
            );
          })}
          <path
            d={
              k
                ? "M0 563L365 702 720 563V720H0Z"
                : "M0 503L360 648 720 503V720H0Z"
            }
          />
        </g>
      ))}
    </svg>
  );
}

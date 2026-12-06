import type { ReactNode } from "react";

/** Minimal inline icons (decorative: every button carries a text label). */
function Svg({ children }: { children: ReactNode }) {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      className="size-6"
      fill="none"
      stroke="currentColor"
      strokeWidth={2.2}
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {children}
    </svg>
  );
}

export const ChevronUp = () => (
  <Svg>
    <path d="m6 15 6-6 6 6" />
  </Svg>
);
export const ChevronDown = () => (
  <Svg>
    <path d="m6 9 6 6 6-6" />
  </Svg>
);
export const ChevronLeft = () => (
  <Svg>
    <path d="m15 6-6 6 6 6" />
  </Svg>
);
export const ChevronRight = () => (
  <Svg>
    <path d="m9 6 6 6-6 6" />
  </Svg>
);
export const InfoIcon = () => (
  <Svg>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 11v6M12 7.5v.01" />
  </Svg>
);
export const PlayIcon = () => (
  <Svg>
    <path d="M7 5v14l12-7z" fill="currentColor" />
  </Svg>
);
export const PauseIcon = () => (
  <Svg>
    <path d="M8 5v14M16 5v14" />
  </Svg>
);
export const SoundOnIcon = () => (
  <Svg>
    <path d="M4 9v6h4l5 4V5L8 9zM16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12" />
  </Svg>
);
export const SoundOffIcon = () => (
  <Svg>
    <path d="M4 9v6h4l5 4V5L8 9zM17 9l5 6M22 9l-5 6" />
  </Svg>
);

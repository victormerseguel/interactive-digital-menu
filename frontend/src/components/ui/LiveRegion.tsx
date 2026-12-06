/** Polite screen-reader announcements for non-visual feedback (e.g. reordering). */
export function LiveRegion({ message }: { message: string }) {
  return (
    <p aria-live="polite" className="sr-only" role="status">
      {message}
    </p>
  );
}

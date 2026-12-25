"use client";

import { useId } from "react";

interface Props {
  label: string;
  hint: string;
  button: string;
  busy: boolean;
  onPick: (file: File) => void;
}

export function ImagePicker({ label, hint, button, busy, onPick }: Props) {
  const id = useId();
  return (
    <div>
      <p id={`${id}-label`} className="font-semibold">
        {label}
      </p>
      <p id={`${id}-hint`} className="text-base text-muted">
        {hint}
      </p>
      {/* A real file input stretched over the box: it works with keyboard, touch and drag-and-drop. */}
      <div className="relative mt-3 grid min-h-32 place-items-center rounded-lg border-2 border-dashed border-field bg-ground p-4 focus-within:outline-3 focus-within:outline-offset-2 focus-within:outline-link hover:bg-calm-soft">
        <span aria-hidden="true" className="button button-quiet">
          {button}
        </span>
        <input
          type="file"
          accept="image/*"
          disabled={busy}
          aria-labelledby={`${id}-label`}
          aria-describedby={`${id}-hint`}
          className="absolute inset-0 size-full cursor-pointer opacity-0 disabled:cursor-wait"
          onChange={(event) => {
            const file = event.target.files?.[0];
            event.target.value = ""; // allow choosing the same file again
            if (file) onPick(file);
          }}
        />
      </div>
    </div>
  );
}

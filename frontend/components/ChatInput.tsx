"use client";

import { useState, KeyboardEvent, useRef, useEffect } from "react";
import { Send } from "lucide-react";

interface ChatInputProps {
  onSend: (content: string) => void;
  disabled?: boolean;
}

export default function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 160)}px`;
    }
  }, [value]);

  function handleKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  }

  function submit() {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
  }

  return (
    <div className="border-t border-gray-800 bg-gray-950 px-4 py-4">
      <div className="mx-auto flex max-w-3xl items-end gap-3 rounded-xl border border-gray-700 bg-gray-900 px-4 py-3 focus-within:border-[#943C16] transition">
        <textarea
          ref={textareaRef}
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder="Ask a HR question…"
          rows={1}
          className="flex-1 resize-none bg-transparent text-sm text-white placeholder-gray-500 outline-none disabled:opacity-50"
        />
        <button
          onClick={submit}
          disabled={!value.trim() || disabled}
          className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-[#943C16] text-white transition hover:bg-[#541D07] disabled:opacity-40 disabled:cursor-not-allowed"
        >
          <Send size={15} />
        </button>
      </div>
      <p className="mt-2 text-center text-xs text-gray-600">
        Press <kbd className="rounded bg-gray-800 px-1 py-0.5 text-gray-400">Enter</kbd> to send,{" "}
        <kbd className="rounded bg-gray-800 px-1 py-0.5 text-gray-400">Shift+Enter</kbd> for new line
      </p>
    </div>
  );
}

"use client";

import { useEffect, useRef } from "react";
import { Bot, User } from "lucide-react";
import { Message } from "@/lib/api";

interface ChatWindowProps {
  messages: Message[];
  streamingContent: string;
  isStreaming: boolean;
  isWaiting: boolean;
}

export default function ChatWindow({ messages, streamingContent, isStreaming, isWaiting }: ChatWindowProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streamingContent, isWaiting]);

  if (messages.length === 0 && !isStreaming && !isWaiting) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-4 px-4 text-center">
        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-[#943C16]/20">
          <Bot size={32} className="text-[#943C16]" />
        </div>
        <div>
          <h2 className="text-xl font-semibold text-white">How can I help?</h2>
          <p className="mt-1 text-sm text-gray-400">
            Ask me anything about HR policies, leave, benefits, or conduct guidelines.
          </p>
        </div>
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 mt-2 w-full max-w-lg">
          {[
            "What is the leave policy?",
            "How do I report a code of conduct violation?",
            "What are the employee benefits?",
            "How many sick days am I entitled to?",
          ].map((hint) => (
            <div
              key={hint}
              className="rounded-xl border border-gray-800 bg-gray-900 px-4 py-3 text-sm text-gray-300 cursor-default"
            >
              {hint}
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6">
      <div className="mx-auto max-w-3xl space-y-6">
        {messages.map((msg) => (
          <MessageBubble key={msg.id} role={msg.role} content={msg.content} />
        ))}

        {/* Waiting dots — shown before first chunk arrives */}
        {isWaiting && !streamingContent && (
          <TypingIndicator />
        )}

        {/* Streaming assistant message */}
        {isStreaming && streamingContent && (
          <MessageBubble
            role="assistant"
            content={streamingContent}
            streaming
          />
        )}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}

function TypingIndicator() {
  return (
    <div className="flex gap-3">
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-gray-700 text-white">
        <Bot size={16} />
      </div>
      <div className="flex items-center gap-1.5 rounded-2xl rounded-tl-sm bg-gray-800 px-4 py-3">
        <span className="h-2 w-2 rounded-full bg-[#943C16] animate-bounce [animation-delay:0ms]" />
        <span className="h-2 w-2 rounded-full bg-[#943C16] animate-bounce [animation-delay:150ms]" />
        <span className="h-2 w-2 rounded-full bg-[#943C16] animate-bounce [animation-delay:300ms]" />
      </div>
    </div>
  );
}

function MessageBubble({
  role,
  content,
  streaming,
}: {
  role: "user" | "assistant";
  content: string;
  streaming?: boolean;
}) {
  const isUser = role === "user";

  return (
    <div className={`flex gap-3 ${isUser ? "flex-row-reverse" : ""}`}>
      {/* Avatar */}
      <div
        className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-white ${
          isUser ? "bg-[#943C16]" : "bg-gray-700"
        }`}
      >
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>

      {/* Bubble */}
      <div
        className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
          isUser
            ? "bg-[#943C16] text-white rounded-tr-sm"
            : "bg-gray-800 text-gray-100 rounded-tl-sm"
        }`}
      >
        {content}
        {streaming && (
          <span className="ml-1 inline-block h-4 w-0.5 animate-pulse bg-[#943C16]" />
        )}
      </div>
    </div>
  );
}

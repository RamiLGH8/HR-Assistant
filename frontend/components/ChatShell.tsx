"use client";

import { useState, useEffect, useCallback } from "react";
import { useRouter } from "next/navigation";
import { Menu } from "lucide-react";
import { getMessages, sendMessageStream, Message } from "@/lib/api";
import { useAuth } from "@/contexts/AuthContext";
import Sidebar from "@/components/Sidebar";
import ChatWindow from "@/components/ChatWindow";
import ChatInput from "@/components/ChatInput";

interface ChatShellProps {
  conversationId?: string;
}

export default function ChatShell({ conversationId }: ChatShellProps) {
  const { token, isLoading: authLoading } = useAuth();
  const router = useRouter();

  const [messages, setMessages] = useState<Message[]>([]);
  const [streamingContent, setStreamingContent] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const [isWaiting, setIsWaiting] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sidebarRefresh, setSidebarRefresh] = useState(0);
  const [activeConvId, setActiveConvId] = useState<string | undefined>(conversationId);

  // Guard: redirect to login if not authenticated
  useEffect(() => {
    if (!authLoading && !token) {
      router.replace("/login");
    }
  }, [authLoading, token, router]);

  // Load history when conversationId changes
  useEffect(() => {
    setMessages([]);
    setStreamingContent("");
    setActiveConvId(conversationId);
    if (conversationId) {
      loadHistory(conversationId);
    }
  }, [conversationId]);

  const loadHistory = useCallback(async (id: string) => {
    try {
      const data = await getMessages(id);
      setMessages(data);
    } catch {
      // conversation may still be mid-creation
    }
  }, []);

  async function handleSend(content: string) {
    // Optimistically add user message
    const tempUserMsg: Message = {
      id: `temp-user-${Date.now()}`,
      role: "user",
      content,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    setIsStreaming(true);
    setIsWaiting(true);
    setStreamingContent("");

    try {
      const { stream, conversationId: convId } = await sendMessageStream(content, activeConvId);

      // Store the new conv id to update URL *after* streaming so navigation
      // doesn't unmount this component and kill the stream reader mid-flight.
      let pendingNavConvId: string | undefined;
      if (!activeConvId && convId) {
        setActiveConvId(convId);
        pendingNavConvId = convId;
        setSidebarRefresh((k) => k + 1);
      }

      const reader = stream.getReader();
      const decoder = new TextDecoder();
      let fullText = "";
      let firstChunk = true;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        const chunk = decoder.decode(value, { stream: true });
        if (firstChunk) {
          setIsWaiting(false);
          firstChunk = false;
        }
        fullText += chunk;
        setStreamingContent(fullText);
      }

      // Commit streamed message
      const assistantMsg: Message = {
        id: `temp-assistant-${Date.now()}`,
        role: "assistant",
        content: fullText,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMsg]);

      // Navigate AFTER stream is fully consumed so the component stays mounted
      if (pendingNavConvId) {
        router.replace(`/chat/${pendingNavConvId}`, { scroll: false });
      }
    } catch (err: unknown) {
      const errMsg: Message = {
        id: `temp-error-${Date.now()}`,
        role: "assistant",
        content: `Error: ${err instanceof Error ? err.message : "Something went wrong"}`,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setIsStreaming(false);
      setIsWaiting(false);
      setStreamingContent("");
    }
  }

  if (authLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-gray-950">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-[#943C16] border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="flex h-screen overflow-hidden bg-gray-950">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-20 bg-black/60 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar — always visible on lg, drawer on mobile */}
      <div
        className={`fixed inset-y-0 left-0 z-30 transition-transform lg:static lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <Sidebar
          refreshKey={sidebarRefresh}
          onClose={() => setSidebarOpen(false)}
        />
      </div>

      {/* Main area */}
      <div className="flex flex-1 flex-col min-w-0">
        {/* Mobile top bar */}
        <header className="flex items-center gap-3 border-b border-gray-800 bg-gray-950 px-4 py-3 lg:hidden">
          <button
            onClick={() => setSidebarOpen(true)}
            className="text-gray-400 hover:text-white transition"
          >
            <Menu size={22} />
          </button>
          <span className="font-semibold text-white text-sm">HR Assistant</span>
        </header>

        {/* Chat */}
        <ChatWindow
          messages={messages}
          streamingContent={streamingContent}
          isStreaming={isStreaming}
          isWaiting={isWaiting}
        />
        <ChatInput onSend={handleSend} disabled={isStreaming} />
      </div>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { MessageSquare, Plus, Trash2, LogOut, ChevronLeft } from "lucide-react";
import { getConversations, deleteConversation, Conversation } from "@/lib/api";
import { useAuth } from "@/contexts/AuthContext";

interface SidebarProps {
  refreshKey?: number;
  onClose?: () => void;
}

export default function Sidebar({ refreshKey, onClose }: SidebarProps) {
  const { logout } = useAuth();
  const router = useRouter();
  const pathname = usePathname();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadConversations();
  }, [refreshKey]);

  async function loadConversations() {
    try {
      const data = await getConversations();
      // newest first
      setConversations(data.sort((a, b) => b.created_at.localeCompare(a.created_at)));
    } catch {
      // ignore – user might not be authenticated yet
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(e: React.MouseEvent, id: string) {
    e.preventDefault();
    e.stopPropagation();
    await deleteConversation(id);
    setConversations((prev) => prev.filter((c) => c.id !== id));
    if (pathname === `/chat/${id}`) {
      router.push("/chat");
    }
  }

  function handleLogout() {
    logout();
    router.replace("/login");
  }

  return (
    <aside className="flex h-full w-64 flex-col bg-gray-900 border-r border-gray-800">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-4 border-b border-gray-800">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-[#943C16] text-xs font-bold text-white">
            HR
          </div>
          <span className="font-semibold text-white text-sm">HR Assistant</span>
        </div>
        {onClose && (
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-white transition lg:hidden"
          >
            <ChevronLeft size={20} />
          </button>
        )}
      </div>

      {/* New chat button */}
      <div className="px-3 py-3">
        <Link
          href="/chat"
          onClick={onClose}
          className="flex w-full items-center gap-2 rounded-lg bg-[#943C16] px-3 py-2 text-sm font-medium text-white transition hover:bg-[#541D07]"
        >
          <Plus size={16} />
          New Chat
        </Link>
      </div>

      {/* Conversation list */}
      <nav className="flex-1 overflow-y-auto px-3 py-1 space-y-0.5">
        {loading ? (
          <p className="px-2 py-4 text-xs text-gray-500 text-center">Loading…</p>
        ) : conversations.length === 0 ? (
          <p className="px-2 py-4 text-xs text-gray-500 text-center">No conversations yet</p>
        ) : (
          conversations.map((conv) => {
            const isActive = pathname === `/chat/${conv.id}`;
            return (
              <Link
                key={conv.id}
                href={`/chat/${conv.id}`}
                onClick={onClose}
                className={`group flex items-center justify-between rounded-lg px-3 py-2 text-sm transition ${
                  isActive
                    ? "bg-[#541D07]/70 text-white"
                    : "text-gray-300 hover:bg-[#943C16]/10 hover:text-white"
                }`}
              >
                <div className="flex items-center gap-2 min-w-0">
                  <MessageSquare size={14} className="shrink-0 text-gray-400" />
                  <span className="truncate">{conv.title}</span>
                </div>
                <button
                  onClick={(e) => handleDelete(e, conv.id)}
                  className="ml-2 shrink-0 text-gray-500 opacity-0 group-hover:opacity-100 hover:text-red-400 transition"
                  title="Delete conversation"
                >
                  <Trash2 size={14} />
                </button>
              </Link>
            );
          })
        )}
      </nav>

      {/* Logout */}
      <div className="border-t border-gray-800 px-3 py-3">
        <button
          onClick={handleLogout}
          className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-gray-400 transition hover:bg-gray-800 hover:text-white"
        >
          <LogOut size={16} />
          Sign out
        </button>
      </div>
    </aside>
  );
}

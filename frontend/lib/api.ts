const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("token");
}

function authHeaders(): HeadersInit {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// ─── Auth ────────────────────────────────────────────────────────────────────

export async function register(email: string, password: string) {
  const res = await fetch(`${BASE_URL}/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error((await res.json()).detail ?? "Registration failed");
  return res.json();
}

export async function login(email: string, password: string): Promise<{ access_token: string; token_type: string }> {
  const res = await fetch(`${BASE_URL}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error((await res.json()).detail ?? "Login failed");
  return res.json();
}

// ─── Conversations ───────────────────────────────────────────────────────────

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
}

export async function getConversations(): Promise<Conversation[]> {
  const res = await fetch(`${BASE_URL}/conversations`, {
    headers: { ...authHeaders() },
  });
  if (!res.ok) throw new Error("Failed to fetch conversations");
  return res.json();
}

export async function deleteConversation(id: string): Promise<void> {
  const res = await fetch(`${BASE_URL}/conversations/${id}`, {
    method: "DELETE",
    headers: { ...authHeaders() },
  });
  if (!res.ok) throw new Error("Failed to delete conversation");
}

// ─── Messages ────────────────────────────────────────────────────────────────

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

export async function getMessages(conversationId: string): Promise<Message[]> {
  const res = await fetch(`${BASE_URL}/conversations/${conversationId}/messages`, {
    headers: { ...authHeaders() },
  });
  if (!res.ok) throw new Error("Failed to fetch messages");
  return res.json();
}

/**
 * Sends a message.  Returns an object with the ReadableStream body and the
 * conversation ID (exposed via the X-Conversation-Id response header).
 */
export async function sendMessageStream(
  content: string,
  conversationId?: string
): Promise<{ stream: ReadableStream<Uint8Array>; conversationId: string }> {
  const token = getToken();
  const res = await fetch(`${BASE_URL}/message`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify({ content, conversation_id: conversationId ?? null }),
  });

  if (!res.ok) throw new Error((await res.json()).detail ?? "Failed to send message");
  if (!res.body) throw new Error("No response body");

  const convId = res.headers.get("X-Conversation-Id") ?? conversationId ?? "";
  return { stream: res.body, conversationId: convId };
}

export type OrderSummary = {
  id: number;
  order_id: string;
  status: string;
  delivery_slot: string | null;
  payment_method: string | null;
  total: number;
  vat: number;
  delivery_address: string | null;
  customer_id: number;
  customer_name: string;
  customer_phone: string;
};

export type OrderItem = {
  sku: string;
  name: string;
  qty: number;
  price: number;
  line_total: number;
};

export type OrderDetail = OrderSummary & {
  items: OrderItem[];
  allowed_statuses: string[];
};

export type ConversationSummary = {
  phone: string;
  last_at: string | null;
  message_count: number;
  last_body: string;
  last_direction: string;
  customer_id: number | null;
  customer_name: string;
};

export type Message = {
  id: number;
  direction: string;
  msg_type: string;
  body: string;
  created_at: string | null;
};

export type ConversationDetail = {
  phone: string;
  customer: { id: number; name: string; phone: string } | null;
  messages: Message[];
};

function apiBase(): string {
  const base = process.env.BACKEND_API_URL;
  if (!base) throw new Error("BACKEND_API_URL is not set");
  return base.replace(/\/$/, "");
}

function apiKey(): string {
  const key = process.env.DASHBOARD_API_KEY;
  if (!key) throw new Error("DASHBOARD_API_KEY is not set");
  return key;
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${apiBase()}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": apiKey(),
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${path}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export function listOrders(status?: string) {
  const q = status ? `?status=${encodeURIComponent(status)}` : "";
  return apiFetch<{ orders: OrderSummary[] }>(`/api/orders${q}`);
}

export function getOrder(orderId: string) {
  return apiFetch<OrderDetail>(`/api/orders/${encodeURIComponent(orderId)}`);
}

export function updateOrderStatus(orderId: string, status: string) {
  return apiFetch<{ order_id: string; status: string }>(
    `/api/orders/${encodeURIComponent(orderId)}/status`,
    { method: "POST", body: JSON.stringify({ status }) }
  );
}

export function listConversations() {
  return apiFetch<{ conversations: ConversationSummary[] }>("/api/conversations");
}

export function getConversation(phone: string) {
  return apiFetch<ConversationDetail>(
    `/api/conversations/${encodeURIComponent(phone)}`
  );
}

export type CatalogStats = {
  total_skus: number;
  categories: { name: string; count: number }[];
};

export type CatalogImportResult = {
  ok: boolean;
  filename: string;
  prune: boolean;
  imported: number;
  pruned: number;
  total_in_db: number;
};

export function getCatalogStats() {
  return apiFetch<CatalogStats>("/api/catalog/stats");
}

export async function importCatalogFile(
  file: File,
  prune: boolean
): Promise<CatalogImportResult> {
  const form = new FormData();
  form.append("file", file);
  form.append("prune", prune ? "true" : "false");

  const res = await fetch(`${apiBase()}/api/catalog/import`, {
    method: "POST",
    headers: {
      "X-API-Key": apiKey(),
    },
    body: form,
    cache: "no-store",
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} /api/catalog/import: ${text}`);
  }
  return res.json() as Promise<CatalogImportResult>;
}

export function formatStatus(status: string): string {
  return status.replaceAll("_", " ");
}

export function formatMoney(amount: number): string {
  return `AED ${amount.toFixed(2)}`;
}

export function formatWhen(iso: string | null): string {
  if (!iso) return "—";
  try {
    return new Date(iso).toLocaleString("en-GB", {
      day: "2-digit",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return iso;
  }
}

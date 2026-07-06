import type {
  BotConfig,
  ConversationSummary,
  Customer,
  KnowledgeDocument,
  Message,
  Metrics,
  Ticket,
  User
} from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const demoUser: User = {
  id: "demo-user",
  email: "admin@techeande.demo",
  full_name: "Admin Demo",
  role: "admin"
};

const demoMetrics: Metrics = {
  active_conversations: 18,
  waiting_human: 4,
  open_tickets: 7,
  resolved_tickets: 26,
  containment_rate: 0.78,
  avg_first_response_seconds: 3,
  sales_leads: 9,
  retention_risk: 3
};

const demoConversations: ConversationSummary[] = [
  {
    id: "conv-demo-1",
    channel: "webchat",
    status: "open",
    intent: "technical_support",
    risk_level: "low",
    last_message_at: new Date().toISOString(),
    customer_name: "Maria Fernanda Rojas",
    customer_phone: "+*** *** 0001"
  },
  {
    id: "conv-demo-2",
    channel: "whatsapp",
    status: "waiting_human",
    intent: "retention",
    risk_level: "medium",
    last_message_at: new Date(Date.now() - 1800000).toISOString(),
    customer_name: "Carlos Medina",
    customer_phone: "+*** *** 0002"
  },
  {
    id: "conv-demo-3",
    channel: "whatsapp",
    status: "open",
    intent: "sales",
    risk_level: "low",
    last_message_at: new Date(Date.now() - 3600000).toISOString(),
    customer_name: "Andes Market SRL",
    customer_phone: "+*** *** 0003"
  }
];

const demoMessages: Message[] = [
  {
    id: "msg-1",
    conversation_id: "conv-demo-1",
    sender_type: "customer",
    content: "Mi internet esta lento desde anoche",
    message_metadata: {},
    created_at: new Date(Date.now() - 240000).toISOString()
  },
  {
    id: "msg-2",
    conversation_id: "conv-demo-1",
    sender_type: "bot",
    content: "Vamos a revisar router, luces de fibra y saturacion WiFi. Si persiste, puedo abrir un ticket tecnico.",
    message_metadata: { intent: "technical_support" },
    created_at: new Date(Date.now() - 200000).toISOString()
  }
];

const demoTickets: Ticket[] = [
  {
    id: "ticket-demo-1",
    code: "TCH-1001",
    category: "facturacion",
    priority: "medium",
    status: "open",
    subject: "Revision de cobro duplicado",
    description: "Cliente reporta cobro duplicado en factura simulada.",
    created_at: new Date(Date.now() - 7200000).toISOString(),
    updated_at: new Date(Date.now() - 3600000).toISOString()
  },
  {
    id: "ticket-demo-2",
    code: "TCH-1002",
    category: "soporte_tecnico",
    priority: "high",
    status: "in_progress",
    subject: "Falla de fibra zona norte",
    description: "Posible degradacion de enlace, pendiente confirmacion NOC.",
    created_at: new Date(Date.now() - 5400000).toISOString(),
    updated_at: new Date(Date.now() - 1200000).toISOString()
  }
];

const demoCustomers: Customer[] = [
  {
    id: "cli-1001",
    external_id: "CLI-1001",
    full_name: "Maria Fernanda Rojas",
    phone: "+*** *** 0001",
    email: "ma***@demo.bo",
    plan_name: "Fibra Hogar 300",
    billing_status: "al_dia",
    balance_cents: 0,
    verified: true
  },
  {
    id: "cli-1002",
    external_id: "CLI-1002",
    full_name: "Carlos Medina",
    phone: "+*** *** 0002",
    email: "ca***@demo.bo",
    plan_name: "Fibra Hogar 100",
    billing_status: "mora",
    balance_cents: null,
    verified: false
  }
];

const demoKnowledge: KnowledgeDocument[] = [
  { id: "kb-1", title: "FAQ soporte fibra", source_type: "demo", chunks: 1, created_at: new Date().toISOString() },
  { id: "kb-2", title: "Politicas comerciales", source_type: "demo", chunks: 1, created_at: new Date().toISOString() },
  { id: "kb-3", title: "Preguntas frecuentes", source_type: "demo", chunks: 1, created_at: new Date().toISOString() }
];

const demoConfig: BotConfig[] = [
  {
    key: "guardrails",
    value: {
      human_validation_required: ["cancelaciones", "pagos", "cambios_de_plan", "descuentos"],
      pii_policy: "mask_until_verified"
    }
  },
  {
    key: "channels",
    value: { webchat: true, whatsapp: true, voice: false }
  }
];

async function request<T>(path: string, token?: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {})
    },
    cache: "no-store"
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json() as Promise<T>;
}

export async function login(email: string, password: string): Promise<{ access_token: string; user: User; fallback: boolean }> {
  try {
    const response = await request<{ access_token: string; user: User }>("/api/auth/login", undefined, {
      method: "POST",
      body: JSON.stringify({ email, password })
    });
    return { ...response, fallback: false };
  } catch {
    if (email === "admin@techeande.demo" && password === "Demo12345!") {
      return { access_token: "demo-token", user: demoUser, fallback: true };
    }
    throw new Error("Credenciales invalidas o API no disponible");
  }
}

export async function getMetrics(token: string): Promise<Metrics> {
  try {
    return await request<Metrics>("/api/admin/metrics", token);
  } catch {
    return demoMetrics;
  }
}

export async function getConversations(token: string): Promise<ConversationSummary[]> {
  try {
    return await request<ConversationSummary[]>("/api/admin/conversations", token);
  } catch {
    return demoConversations;
  }
}

export async function getMessages(token: string, conversationId: string): Promise<Message[]> {
  try {
    return await request<Message[]>(`/api/admin/conversations/${conversationId}/messages`, token);
  } catch {
    return demoMessages.map((message) => ({ ...message, conversation_id: conversationId }));
  }
}

export async function getTickets(token: string): Promise<Ticket[]> {
  try {
    return await request<Ticket[]>("/api/admin/tickets", token);
  } catch {
    return demoTickets;
  }
}

export async function getCustomers(token: string): Promise<Customer[]> {
  try {
    return await request<Customer[]>("/api/admin/customers", token);
  } catch {
    return demoCustomers;
  }
}

export async function getKnowledge(token: string): Promise<KnowledgeDocument[]> {
  try {
    return await request<KnowledgeDocument[]>("/api/admin/knowledge", token);
  } catch {
    return demoKnowledge;
  }
}

export async function getBotConfig(token: string): Promise<BotConfig[]> {
  try {
    return await request<BotConfig[]>("/api/admin/bot-config", token);
  } catch {
    return demoConfig;
  }
}

export async function sendWebChatMessage(payload: {
  content: string;
  conversation_id?: string;
  customer_name?: string;
  phone?: string;
  verification_last4?: string;
}) {
  try {
    return await request<{
      conversation_id: string;
      message: Message;
      intent: string;
      handoff_required: boolean;
      ticket_id?: string | null;
    }>("/api/chat/web/message", undefined, {
      method: "POST",
      body: JSON.stringify(payload)
    });
  } catch {
    return {
      conversation_id: payload.conversation_id || "webchat-demo",
      intent: "technical_support",
      handoff_required: false,
      ticket_id: null,
      message: {
        id: crypto.randomUUID(),
        conversation_id: payload.conversation_id || "webchat-demo",
        sender_type: "bot",
        content:
          "Demo local: puedo ayudarte con soporte, facturacion, ventas, retencion o tickets. Conecta el backend para respuestas IA completas.",
        message_metadata: {},
        created_at: new Date().toISOString()
      } satisfies Message
    };
  }
}

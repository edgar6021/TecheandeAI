export type Role = "admin" | "supervisor" | "agent" | "analyst";

export type User = {
  id: string;
  email: string;
  full_name: string;
  role: Role;
};

export type Metrics = {
  active_conversations: number;
  waiting_human: number;
  open_tickets: number;
  resolved_tickets: number;
  containment_rate: number;
  avg_first_response_seconds: number;
  sales_leads: number;
  retention_risk: number;
};

export type ConversationSummary = {
  id: string;
  channel: "webchat" | "whatsapp" | "admin";
  status: "open" | "waiting_human" | "assigned" | "closed";
  intent: string | null;
  risk_level: "low" | "medium" | "high";
  last_message_at: string;
  customer_name: string;
  customer_phone?: string | null;
};

export type Message = {
  id: string;
  conversation_id: string;
  sender_type: "customer" | "bot" | "agent" | "system";
  content: string;
  message_metadata: Record<string, unknown>;
  created_at: string;
};

export type Ticket = {
  id: string;
  code: string;
  category: string;
  priority: "low" | "medium" | "high" | "urgent";
  status: "open" | "in_progress" | "waiting_customer" | "resolved" | "closed";
  subject: string;
  description: string;
  created_at: string;
  updated_at: string;
};

export type Customer = {
  id: string;
  external_id?: string | null;
  full_name: string;
  phone?: string | null;
  email?: string | null;
  plan_name?: string | null;
  billing_status: string;
  balance_cents?: number | null;
  verified: boolean;
};

export type KnowledgeDocument = {
  id: string;
  title: string;
  source_type: string;
  chunks: number;
  created_at: string;
};

export type BotConfig = {
  key: string;
  value: Record<string, unknown>;
};

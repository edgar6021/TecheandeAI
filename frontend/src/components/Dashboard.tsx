"use client";

import {
  BarChart3,
  BookOpen,
  Bot,
  CheckCircle2,
  Clock3,
  Headphones,
  LockKeyhole,
  LogOut,
  MessageSquareText,
  RefreshCw,
  Settings,
  ShieldAlert,
  TicketCheck,
  UsersRound,
  Wifi
} from "lucide-react";
import { useCallback, useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";
import clsx from "clsx";

import {
  getBotConfig,
  getConversations,
  getCustomers,
  getKnowledge,
  getMessages,
  getMetrics,
  getTickets,
  login
} from "@/lib/api";
import type { BotConfig, ConversationSummary, Customer, KnowledgeDocument, Message, Metrics, Ticket, User } from "@/lib/types";
import { WebChatWidget } from "./WebChatWidget";

type View = "overview" | "conversations" | "tickets" | "customers" | "knowledge" | "settings";

const navItems: { id: View; label: string; icon: typeof BarChart3 }[] = [
  { id: "overview", label: "Metricas", icon: BarChart3 },
  { id: "conversations", label: "Conversaciones", icon: MessageSquareText },
  { id: "tickets", label: "Tickets", icon: TicketCheck },
  { id: "customers", label: "Clientes", icon: UsersRound },
  { id: "knowledge", label: "Conocimiento", icon: BookOpen },
  { id: "settings", label: "Bot", icon: Settings }
];

export function Dashboard() {
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [view, setView] = useState<View>("overview");
  const [fallback, setFallback] = useState(false);
  const [loading, setLoading] = useState(false);
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [selectedConversation, setSelectedConversation] = useState<string | null>(null);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [knowledge, setKnowledge] = useState<KnowledgeDocument[]>([]);
  const [config, setConfig] = useState<BotConfig[]>([]);

  const loadData = useCallback(
    async (activeToken = token) => {
      if (!activeToken) return;
      setLoading(true);
      try {
        const [metricsData, conversationsData, ticketsData, customersData, knowledgeData, configData] = await Promise.all([
          getMetrics(activeToken),
          getConversations(activeToken),
          getTickets(activeToken),
          getCustomers(activeToken),
          getKnowledge(activeToken),
          getBotConfig(activeToken)
        ]);
        setMetrics(metricsData);
        setConversations(conversationsData);
        setTickets(ticketsData);
        setCustomers(customersData);
        setKnowledge(knowledgeData);
        setConfig(configData);
        const firstConversation = conversationsData[0]?.id ?? null;
        setSelectedConversation((current) => current ?? firstConversation);
        if (firstConversation) {
          setMessages(await getMessages(activeToken, firstConversation));
        }
      } finally {
        setLoading(false);
      }
    },
    [token]
  );

  useEffect(() => {
    const storedToken = localStorage.getItem("telcobot.token");
    const storedUser = localStorage.getItem("telcobot.user");
    if (storedToken && storedUser) {
      setToken(storedToken);
      setUser(JSON.parse(storedUser) as User);
      setFallback(storedToken === "demo-token");
    }
  }, []);

  useEffect(() => {
    if (!token) return;
    void loadData(token);
  }, [loadData, token]);

  async function handleLogin(email: string, password: string) {
    const response = await login(email, password);
    setToken(response.access_token);
    setUser(response.user);
    setFallback(response.fallback);
    localStorage.setItem("telcobot.token", response.access_token);
    localStorage.setItem("telcobot.user", JSON.stringify(response.user));
  }

  async function openConversation(conversationId: string) {
    setSelectedConversation(conversationId);
    if (token) {
      setMessages(await getMessages(token, conversationId));
    }
  }

  function logout() {
    setToken(null);
    setUser(null);
    localStorage.removeItem("telcobot.token");
    localStorage.removeItem("telcobot.user");
  }

  if (!token || !user) {
    return <LoginPanel onLogin={handleLogin} />;
  }

  return (
    <main className="min-h-screen bg-surface">
      <div className="flex min-h-screen flex-col lg:flex-row">
        <aside className="border-b border-line bg-white lg:w-64 lg:border-b-0 lg:border-r">
          <div className="flex items-center gap-3 px-4 py-4">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-brand text-white">
              <Bot className="h-5 w-5" aria-hidden />
            </div>
            <div>
              <p className="text-sm font-semibold text-ink">Techeande</p>
              <p className="text-xs text-slate-500">TelcoBot AI</p>
            </div>
          </div>
          <nav className="flex gap-1 overflow-x-auto px-3 pb-3 lg:block lg:space-y-1 lg:overflow-visible">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <button
                  key={item.id}
                  className={clsx(
                    "focus-ring flex min-h-10 min-w-max items-center gap-2 rounded-md px-3 py-2 text-sm font-medium lg:w-full",
                    view === item.id ? "bg-slate-900 text-white" : "text-slate-700 hover:bg-slate-100"
                  )}
                  onClick={() => setView(item.id)}
                  title={item.label}
                >
                  <Icon className="h-4 w-4" aria-hidden />
                  {item.label}
                </button>
              );
            })}
          </nav>
        </aside>

        <section className="min-w-0 flex-1">
          <header className="flex flex-col gap-3 border-b border-line bg-white px-4 py-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h1 className="text-xl font-semibold text-ink">Panel administrativo</h1>
              <p className="text-sm text-slate-500">
                {user.full_name} · {user.role}
                {fallback ? " · modo demo local" : ""}
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <button
                className="focus-ring inline-flex h-10 items-center gap-2 rounded-md border border-line bg-white px-3 text-sm font-medium text-slate-700 hover:bg-slate-50"
                onClick={() => void loadData()}
                disabled={loading}
                title="Actualizar"
              >
                <RefreshCw className={clsx("h-4 w-4", loading && "animate-spin")} aria-hidden />
                Actualizar
              </button>
              <button
                className="focus-ring inline-flex h-10 items-center gap-2 rounded-md border border-line bg-white px-3 text-sm font-medium text-slate-700 hover:bg-slate-50"
                onClick={logout}
                title="Cerrar sesion"
              >
                <LogOut className="h-4 w-4" aria-hidden />
                Salir
              </button>
            </div>
          </header>

          <div className="grid gap-4 p-4 xl:grid-cols-[1fr_360px]">
            <div className="min-w-0">
              {view === "overview" && <Overview metrics={metrics} conversations={conversations} tickets={tickets} />}
              {view === "conversations" && (
                <ConversationsView
                  conversations={conversations}
                  messages={messages}
                  selectedConversation={selectedConversation}
                  onSelect={(id) => void openConversation(id)}
                />
              )}
              {view === "tickets" && <TicketsView tickets={tickets} />}
              {view === "customers" && <CustomersView customers={customers} />}
              {view === "knowledge" && <KnowledgeView documents={knowledge} />}
              {view === "settings" && <SettingsView config={config} />}
            </div>
            <WebChatWidget />
          </div>
        </section>
      </div>
    </main>
  );
}

function LoginPanel({ onLogin }: { onLogin: (email: string, password: string) => Promise<void> }) {
  const [email, setEmail] = useState("admin@techeande.demo");
  const [password, setPassword] = useState("Demo12345!");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await onLogin(email, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo iniciar sesion");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-surface p-4">
      <form onSubmit={submit} className="w-full max-w-md rounded-lg border border-line bg-white p-5 shadow-soft">
        <div className="mb-5 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-brand text-white">
            <LockKeyhole className="h-5 w-5" aria-hidden />
          </div>
          <div>
            <h1 className="text-lg font-semibold text-ink">Techeande TelcoBot AI</h1>
            <p className="text-sm text-slate-500">Acceso administrativo</p>
          </div>
        </div>
        <label className="mb-3 block">
          <span className="mb-1 block text-sm font-medium text-slate-700">Email</span>
          <input
            className="focus-ring h-10 w-full rounded-md border border-line px-3 text-sm"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            type="email"
          />
        </label>
        <label className="mb-4 block">
          <span className="mb-1 block text-sm font-medium text-slate-700">Password</span>
          <input
            className="focus-ring h-10 w-full rounded-md border border-line px-3 text-sm"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            type="password"
          />
        </label>
        {error ? <p className="mb-3 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}
        <button
          className="focus-ring h-10 w-full rounded-md bg-slate-900 px-4 text-sm font-semibold text-white hover:bg-slate-800"
          disabled={loading}
        >
          {loading ? "Ingresando..." : "Ingresar"}
        </button>
      </form>
    </main>
  );
}

function Overview({
  metrics,
  conversations,
  tickets
}: {
  metrics: Metrics | null;
  conversations: ConversationSummary[];
  tickets: Ticket[];
}) {
  const cards = useMemo(
    () => [
      { label: "Conversaciones activas", value: metrics?.active_conversations ?? 0, icon: MessageSquareText, tone: "bg-blue-50 text-blue-700" },
      { label: "Esperando humano", value: metrics?.waiting_human ?? 0, icon: Headphones, tone: "bg-amber-50 text-amber-700" },
      { label: "Tickets abiertos", value: metrics?.open_tickets ?? 0, icon: TicketCheck, tone: "bg-teal-50 text-teal-700" },
      { label: "Contencion IA", value: `${Math.round((metrics?.containment_rate ?? 0) * 100)}%`, icon: CheckCircle2, tone: "bg-emerald-50 text-emerald-700" }
    ],
    [metrics]
  );

  return (
    <div className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map((card) => {
          const Icon = card.icon;
          return (
            <div key={card.label} className="rounded-lg border border-line bg-white p-4">
              <div className="flex items-center justify-between gap-3">
                <p className="text-sm text-slate-500">{card.label}</p>
                <span className={clsx("rounded-md p-2", card.tone)}>
                  <Icon className="h-4 w-4" aria-hidden />
                </span>
              </div>
              <p className="mt-3 text-2xl font-semibold text-ink">{card.value}</p>
            </div>
          );
        })}
      </div>
      <div className="grid gap-4 xl:grid-cols-2">
        <section className="rounded-lg border border-line bg-white">
          <SectionTitle icon={MessageSquareText} title="Cola omnicanal" />
          <div className="divide-y divide-line">
            {conversations.slice(0, 5).map((conversation) => (
              <ConversationRow key={conversation.id} conversation={conversation} />
            ))}
          </div>
        </section>
        <section className="rounded-lg border border-line bg-white">
          <SectionTitle icon={ShieldAlert} title="Riesgos y acciones" />
          <div className="space-y-3 p-4">
            <Signal label="Validacion humana" value={`${metrics?.waiting_human ?? 0} solicitudes`} />
            <Signal label="Riesgo de retencion" value={`${metrics?.retention_risk ?? 0} clientes`} />
            <Signal label="Tickets criticos" value={`${tickets.filter((ticket) => ticket.priority === "high" || ticket.priority === "urgent").length} casos`} />
          </div>
        </section>
      </div>
    </div>
  );
}

function ConversationsView({
  conversations,
  messages,
  selectedConversation,
  onSelect
}: {
  conversations: ConversationSummary[];
  messages: Message[];
  selectedConversation: string | null;
  onSelect: (id: string) => void;
}) {
  return (
    <div className="grid min-h-[660px] gap-4 xl:grid-cols-[360px_1fr]">
      <section className="rounded-lg border border-line bg-white">
        <SectionTitle icon={MessageSquareText} title="Conversaciones" />
        <div className="divide-y divide-line">
          {conversations.map((conversation) => (
            <button
              key={conversation.id}
              className={clsx(
                "focus-ring block w-full px-4 py-3 text-left hover:bg-slate-50",
                selectedConversation === conversation.id && "bg-teal-50"
              )}
              onClick={() => onSelect(conversation.id)}
            >
              <ConversationRow conversation={conversation} compact />
            </button>
          ))}
        </div>
      </section>
      <section className="rounded-lg border border-line bg-white">
        <SectionTitle icon={Bot} title="Historial" />
        <div className="space-y-3 p-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={clsx(
                "max-w-[85%] rounded-lg px-3 py-2 text-sm",
                message.sender_type === "bot" ? "bg-slate-100 text-slate-800" : "ml-auto bg-slate-900 text-white"
              )}
            >
              {message.content}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function TicketsView({ tickets }: { tickets: Ticket[] }) {
  return (
    <section className="overflow-hidden rounded-lg border border-line bg-white">
      <SectionTitle icon={TicketCheck} title="Tickets" />
      <div className="overflow-x-auto">
        <table className="min-w-full text-left text-sm">
          <thead className="border-b border-line bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Codigo</th>
              <th className="px-4 py-3">Asunto</th>
              <th className="px-4 py-3">Categoria</th>
              <th className="px-4 py-3">Prioridad</th>
              <th className="px-4 py-3">Estado</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {tickets.map((ticket) => (
              <tr key={ticket.id}>
                <td className="px-4 py-3 font-medium text-ink">{ticket.code}</td>
                <td className="px-4 py-3 text-slate-700">{ticket.subject}</td>
                <td className="px-4 py-3 text-slate-600">{ticket.category}</td>
                <td className="px-4 py-3"><Badge value={ticket.priority} /></td>
                <td className="px-4 py-3"><Badge value={ticket.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function CustomersView({ customers }: { customers: Customer[] }) {
  return (
    <section className="overflow-hidden rounded-lg border border-line bg-white">
      <SectionTitle icon={UsersRound} title="Clientes" />
      <div className="overflow-x-auto">
        <table className="min-w-full text-left text-sm">
          <thead className="border-b border-line bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Cliente</th>
              <th className="px-4 py-3">Contacto</th>
              <th className="px-4 py-3">Plan</th>
              <th className="px-4 py-3">Facturacion</th>
              <th className="px-4 py-3">Validado</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {customers.map((customer) => (
              <tr key={customer.id}>
                <td className="px-4 py-3">
                  <p className="font-medium text-ink">{customer.full_name}</p>
                  <p className="text-xs text-slate-500">{customer.external_id}</p>
                </td>
                <td className="px-4 py-3 text-slate-600">
                  <p>{customer.phone}</p>
                  <p className="text-xs">{customer.email}</p>
                </td>
                <td className="px-4 py-3 text-slate-700">{customer.plan_name}</td>
                <td className="px-4 py-3"><Badge value={customer.billing_status} /></td>
                <td className="px-4 py-3">{customer.verified ? <Badge value="validado" /> : <Badge value="pendiente" />}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function KnowledgeView({ documents }: { documents: KnowledgeDocument[] }) {
  return (
    <section className="rounded-lg border border-line bg-white">
      <SectionTitle icon={BookOpen} title="Base de conocimiento" />
      <div className="grid gap-3 p-4 md:grid-cols-2">
        {documents.map((document) => (
          <div key={document.id} className="rounded-lg border border-line p-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <h3 className="font-medium text-ink">{document.title}</h3>
                <p className="mt-1 text-sm text-slate-500">{document.source_type} · {document.chunks} chunks RAG</p>
              </div>
              <BookOpen className="h-4 w-4 text-brand" aria-hidden />
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

function SettingsView({ config }: { config: BotConfig[] }) {
  return (
    <div className="space-y-4">
      <section className="rounded-lg border border-line bg-white">
        <SectionTitle icon={Settings} title="Configuracion del bot" />
        <div className="grid gap-3 p-4 md:grid-cols-2">
          {config.map((item) => (
            <div key={item.key} className="rounded-lg border border-line p-4">
              <h3 className="font-medium text-ink">{item.key}</h3>
              <pre className="mt-3 max-h-44 overflow-auto rounded-md bg-slate-950 p-3 text-xs text-slate-100">
                {JSON.stringify(item.value, null, 2)}
              </pre>
            </div>
          ))}
        </div>
      </section>
      <section className="rounded-lg border border-line bg-white">
        <SectionTitle icon={Wifi} title="Canales" />
        <div className="grid gap-3 p-4 sm:grid-cols-2">
          <Signal label="Webchat" value="Activo" />
          <Signal label="WhatsApp Cloud API" value="Webhook listo" />
        </div>
      </section>
    </div>
  );
}

function SectionTitle({ icon: Icon, title }: { icon: typeof BarChart3; title: string }) {
  return (
    <div className="flex items-center gap-2 border-b border-line px-4 py-3">
      <Icon className="h-4 w-4 text-brand" aria-hidden />
      <h2 className="text-sm font-semibold text-ink">{title}</h2>
    </div>
  );
}

function ConversationRow({ conversation, compact = false }: { conversation: ConversationSummary; compact?: boolean }) {
  return (
    <div className={clsx(!compact && "px-4 py-3")}>
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="truncate text-sm font-medium text-ink">{conversation.customer_name}</p>
          <p className="mt-1 text-xs text-slate-500">{conversation.channel} · {conversation.intent ?? "general"}</p>
        </div>
        <Badge value={conversation.status} />
      </div>
      <div className="mt-2 flex items-center gap-2 text-xs text-slate-500">
        <Clock3 className="h-3.5 w-3.5" aria-hidden />
        {new Date(conversation.last_message_at).toLocaleString("es-BO", { hour: "2-digit", minute: "2-digit", day: "2-digit", month: "short" })}
      </div>
    </div>
  );
}

function Signal({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 rounded-lg border border-line px-4 py-3">
      <span className="text-sm text-slate-600">{label}</span>
      <span className="text-sm font-semibold text-ink">{value}</span>
    </div>
  );
}

function Badge({ value }: { value: string }) {
  const tone =
    value.includes("high") || value.includes("urgent") || value.includes("waiting") || value.includes("pendiente")
      ? "bg-amber-50 text-amber-700"
      : value.includes("open") || value.includes("in_progress") || value.includes("validado")
        ? "bg-teal-50 text-teal-700"
        : "bg-slate-100 text-slate-700";
  return <span className={clsx("inline-flex rounded-md px-2 py-1 text-xs font-medium", tone)}>{value.replaceAll("_", " ")}</span>;
}

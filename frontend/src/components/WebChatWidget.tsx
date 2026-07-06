"use client";

import { Bot, Send, UserRound } from "lucide-react";
import { useState } from "react";
import type { FormEvent } from "react";
import clsx from "clsx";

import { sendWebChatMessage } from "@/lib/api";
import type { Message } from "@/lib/types";

type LocalMessage = Pick<Message, "id" | "sender_type" | "content" | "created_at">;

export function WebChatWidget({ expanded = false }: { expanded?: boolean }) {
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [name, setName] = useState("Cliente Demo");
  const [phone, setPhone] = useState("+59170010001");
  const [verification, setVerification] = useState("");
  const [input, setInput] = useState("Mi internet esta lento");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<LocalMessage[]>([
    {
      id: "welcome",
      sender_type: "bot",
      content: "Hola, soy Techeande TelcoBot AI. Puedo ayudarte con soporte, facturacion, ventas, retencion o tickets.",
      created_at: new Date().toISOString()
    }
  ]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const content = input.trim();
    if (!content) return;

    const customerMessage: LocalMessage = {
      id: crypto.randomUUID(),
      sender_type: "customer",
      content,
      created_at: new Date().toISOString()
    };
    setMessages((current) => [...current, customerMessage]);
    setInput("");
    setLoading(true);
    try {
      const response = await sendWebChatMessage({
        content,
        conversation_id: conversationId,
        customer_name: name,
        phone,
        verification_last4: verification || undefined
      });
      setConversationId(response.conversation_id);
      setMessages((current) => [
        ...current,
        {
          id: response.message.id,
          sender_type: "bot",
          content: response.message.content,
          created_at: response.message.created_at
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <aside className={clsx("rounded-lg border border-line bg-white shadow-soft", expanded ? "min-h-[720px]" : "xl:sticky xl:top-4")}>
      <div className="flex items-center gap-2 border-b border-line px-4 py-3">
        <Bot className="h-4 w-4 text-brand" aria-hidden />
        <h2 className="text-sm font-semibold text-ink">Webchat cliente</h2>
      </div>
      <div className="grid gap-3 border-b border-line p-4 sm:grid-cols-3 xl:grid-cols-1">
        <label className="block">
          <span className="mb-1 block text-xs font-medium text-slate-600">Nombre</span>
          <input className="focus-ring h-9 w-full rounded-md border border-line px-3 text-sm" value={name} onChange={(event) => setName(event.target.value)} />
        </label>
        <label className="block">
          <span className="mb-1 block text-xs font-medium text-slate-600">Telefono</span>
          <input className="focus-ring h-9 w-full rounded-md border border-line px-3 text-sm" value={phone} onChange={(event) => setPhone(event.target.value)} />
        </label>
        <label className="block">
          <span className="mb-1 block text-xs font-medium text-slate-600">Ultimos 4 doc.</span>
          <input
            className="focus-ring h-9 w-full rounded-md border border-line px-3 text-sm"
            value={verification}
            onChange={(event) => setVerification(event.target.value.slice(0, 4))}
            placeholder="1234"
          />
        </label>
      </div>
      <div className={clsx("space-y-3 overflow-y-auto p-4", expanded ? "h-[480px]" : "h-[360px]")}>
        {messages.map((message) => (
          <div key={message.id} className={clsx("flex gap-2", message.sender_type === "customer" && "justify-end")}>
            {message.sender_type === "bot" ? (
              <span className="mt-1 flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-teal-50 text-brand">
                <Bot className="h-4 w-4" aria-hidden />
              </span>
            ) : null}
            <div
              className={clsx(
                "max-w-[82%] rounded-lg px-3 py-2 text-sm leading-5",
                message.sender_type === "customer" ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-800"
              )}
            >
              {message.content}
            </div>
            {message.sender_type === "customer" ? (
              <span className="mt-1 flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-slate-200 text-slate-700">
                <UserRound className="h-4 w-4" aria-hidden />
              </span>
            ) : null}
          </div>
        ))}
        {loading ? <p className="text-sm text-slate-500">TelcoBot esta escribiendo...</p> : null}
      </div>
      <form className="flex gap-2 border-t border-line p-3" onSubmit={submit}>
        <input
          className="focus-ring h-10 min-w-0 flex-1 rounded-md border border-line px-3 text-sm"
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Escribe una consulta"
        />
        <button className="focus-ring inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-slate-900 text-white hover:bg-slate-800" title="Enviar">
          <Send className="h-4 w-4" aria-hidden />
        </button>
      </form>
    </aside>
  );
}

import { WebChatWidget } from "@/components/WebChatWidget";

export default function ChatPage() {
  return (
    <main className="min-h-screen bg-surface p-4 sm:p-6">
      <div className="mx-auto max-w-3xl">
        <WebChatWidget expanded />
      </div>
    </main>
  );
}

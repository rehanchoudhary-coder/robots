'use client';

import { useState, useRef, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const QUICK_PROMPTS = [
  { label: '🤖 ₹4,000 Starter Bot', prompt: 'Suggest the best robot I can build with ₹4,000. I\'m a beginner.' },
  { label: '🔴 Mars Rover ₹17,000', prompt: 'I want to build a Mars-like terrain rover for ₹17,000. What components and tools do I need?' },
  { label: '🏭 Factory Arm ₹42,000', prompt: 'Build me a robotic arm for factory automation with a ₹42,000 budget.' },
  { label: '🌊 Underwater ₹25,000', prompt: 'I want an underwater ROV robot for ₹25,000. What are the best waterproof components?' },
];

function formatMessage(content: string): string {
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/^### (.*$)/gm, '<h3 class="text-[#4F9C8F] font-bold text-lg mt-4 mb-2">$1</h3>')
    .replace(/^## (.*$)/gm, '<h2 class="text-[#D4A574] font-bold text-xl mt-4 mb-2">$1</h2>')
    .replace(/^# (.*$)/gm, '<h1 class="text-white font-black text-2xl mt-4 mb-2">$1</h1>')
    .replace(/^- (.*$)/gm, '<div class="flex gap-2 ml-2 my-1"><span class="text-[#4F9C8F] mt-0.5">▸</span><span>$1</span></div>')
    .replace(/^(\d+)\. (.*$)/gm, '<div class="flex gap-2 ml-2 my-1"><span class="text-[#D4A574] font-mono font-bold min-w-[20px]">$1.</span><span>$2</span></div>')
    .replace(/`(.*?)`/g, '<code class="bg-[#1a2235] text-[#4F9C8F] px-1.5 py-0.5 rounded text-xs font-mono">$1</code>')
    .replace(/\n\n/g, '<div class="h-3"></div>')
    .replace(/\n/g, '<br/>');
}

/* ── Typing indicator ─────────────────────────────────────────────────────── */
function TypingIndicator() {
  return (
    <div className="flex items-center gap-3 px-5 py-4">
      <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-[#4F9C8F] to-[#D4A574] flex items-center justify-center text-xs font-black text-white shadow-lg shadow-[#4F9C8F]/20">
        AI
      </div>
      <div className="flex gap-1.5">
        {[0, 1, 2].map((i) => (
          <motion.div
            key={i}
            className="w-2 h-2 rounded-full bg-[#4F9C8F]"
            animate={{ y: [0, -8, 0], opacity: [0.3, 1, 0.3] }}
            transition={{
              duration: 0.8,
              repeat: Infinity,
              delay: i * 0.15,
              ease: 'easeInOut',
            }}
          />
        ))}
      </div>
      <span className="text-gray-500 text-xs font-mono ml-1">Analyzing components...</span>
    </div>
  );
}

/* ── Message Bubble ───────────────────────────────────────────────────────── */
function MessageBubble({ message, index }: { message: Message; index: number }) {
  const isUser = message.role === 'user';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.3, delay: index * 0.05 }}
      className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}
    >
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-xl flex items-center justify-center text-xs font-black shadow-lg ${
          isUser
            ? 'bg-gradient-to-br from-[#D4A574] to-[#A78BFA] text-white shadow-[#D4A574]/20'
            : 'bg-gradient-to-br from-[#4F9C8F] to-[#D4A574] text-white shadow-[#4F9C8F]/20'
        }`}
      >
        {isUser ? 'U' : 'AI'}
      </div>

      {/* Bubble */}
      <div
        className={`relative max-w-[85%] rounded-2xl px-5 py-4 ${
          isUser
            ? 'bg-gradient-to-br from-[#1a2540] to-[#162035] border border-[#D4A574]/15 ml-auto'
            : 'bg-[#0D1321]/90 border border-[#4F9C8F]/10'
        }`}
      >
        {!isUser && (
          <div className="absolute -top-8 -left-8 w-16 h-16 rounded-full blur-[40px] opacity-10 bg-[#4F9C8F] pointer-events-none" />
        )}
        <div
          className="text-sm leading-relaxed text-gray-200"
          dangerouslySetInnerHTML={{ __html: formatMessage(message.content) }}
        />
        <p className={`text-[10px] font-mono mt-2 ${isUser ? 'text-[#D4A574]/40' : 'text-gray-600'}`}>
          {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </p>
      </div>
    </motion.div>
  );
}

/* ── Main Chatbot Component ───────────────────────────────────────────────── */
export default function RoboChat() {
  const [isOpen, setIsOpen] = useState(false);
  const [isMobile, setIsMobile] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [budget, setBudget] = useState('');
  const [robotType, setRobotType] = useState('');
  const [hasStarted, setHasStarted] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    const checkMobile = () => {
      setIsMobile(window.innerWidth < 768 || ('ontouchstart' in window && window.innerWidth < 1024));
    };
    checkMobile();
    window.addEventListener('resize', checkMobile);
    return () => window.removeEventListener('resize', checkMobile);
  }, []);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading, scrollToBottom]);

  useEffect(() => {
    if (isOpen && !isMobile && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isOpen, isMobile]);

  const sendMessage = async (content: string) => {
    if (!content.trim() || isLoading) return;

    setError(null);
    setHasStarted(true);

    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: content.trim(),
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const conversationHistory = [...messages, userMessage].map((m) => ({
        role: m.role,
        content: m.content,
      }));

      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: conversationHistory,
          budget: budget || undefined,
          robotType: robotType || undefined,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to get response');
      }

      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: data.message,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);

      if (data.recommendedComponentIds && data.recommendedComponentIds.length > 0) {
        window.dispatchEvent(
          new CustomEvent('llm-components-updated', {
            detail: { componentIds: data.recommendedComponentIds },
          })
        );
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong');
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage(input);
    }
  };

  const clearChat = () => {
    setMessages([]);
    setHasStarted(false);
    setError(null);
  };

  return (
    <>
      {/* ── Floating Toggle Button (Hidden when full-screen open on mobile) ──── */}
      {(!isOpen || !isMobile) && (
        <motion.button
          onClick={() => setIsOpen(!isOpen)}
          className={`fixed z-[9998] rounded-2xl bg-gradient-to-br from-[#4F9C8F] to-[#D4A574] text-white shadow-2xl shadow-[#4F9C8F]/30 flex items-center justify-center group ${
            isMobile ? 'bottom-4 right-4 w-14 h-14' : 'bottom-6 right-6 w-16 h-16'
          }`}
          whileHover={{ scale: 1.1, boxShadow: '0 0 40px rgba(79, 156, 143, 0.5)' }}
          whileTap={{ scale: 0.9 }}
          animate={isOpen ? { rotate: 0 } : { rotate: 0 }}
        >
          <AnimatePresence mode="wait">
            {isOpen ? (
              <motion.svg
                key="close"
                initial={{ rotate: -90, opacity: 0 }}
                animate={{ rotate: 0, opacity: 1 }}
                exit={{ rotate: 90, opacity: 0 }}
                transition={{ duration: 0.2 }}
                width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"
              >
                <path d="M18 6L6 18M6 6l12 12" />
              </motion.svg>
            ) : (
              <motion.div
                key="open"
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                exit={{ scale: 0 }}
                transition={{ duration: 0.2 }}
                className="relative flex items-center justify-center"
              >
                <svg width={isMobile ? "24" : "28"} height={isMobile ? "24" : "28"} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 2a10 10 0 0 1 10 10c0 5.523-4.477 10-10 10a10 10 0 0 1-4.93-1.298L2 22l1.298-5.07A10 10 0 0 1 12 2z" />
                  <circle cx="8" cy="12" r="1" fill="currentColor" />
                  <circle cx="12" cy="12" r="1" fill="currentColor" />
                  <circle cx="16" cy="12" r="1" fill="currentColor" />
                </svg>
                {/* Pulse ring */}
                <motion.div
                  className="absolute -inset-2 rounded-2xl border-2 border-[#4F9C8F]/40"
                  animate={{ scale: [1, 1.3, 1], opacity: [0.5, 0, 0.5] }}
                  transition={{ duration: 2, repeat: Infinity }}
                />
              </motion.div>
            )}
          </AnimatePresence>
        </motion.button>
      )}

      {/* ── Chat Panel (Mobile Bottom Sheet vs Desktop Floating Bubble) ──────── */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: isMobile ? 100 : 30, scale: isMobile ? 1 : 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: isMobile ? 100 : 30, scale: isMobile ? 1 : 0.9 }}
            transition={{ type: 'spring', stiffness: 300, damping: 30 }}
            className={
              isMobile
                ? 'fixed inset-x-0 bottom-0 top-12 z-[9999] w-full h-[calc(100vh-3rem)] rounded-t-3xl overflow-hidden flex flex-col'
                : 'fixed bottom-28 right-6 z-[9998] w-[420px] max-w-[calc(100vw-2rem)] h-[650px] max-h-[calc(100vh-10rem)] rounded-3xl overflow-hidden flex flex-col'
            }
            style={{
              background: 'linear-gradient(145deg, #0A0F1A 0%, #0D1321 50%, #0A0F1A 100%)',
              border: isMobile ? '1px solid rgba(79, 156, 143, 0.25)' : '1px solid rgba(79, 156, 143, 0.15)',
              boxShadow: '0 25px 80px rgba(0,0,0,0.8), 0 0 40px rgba(79, 156, 143, 0.12)',
            }}
          >
            {/* ── Header ─────────────────────────────────────────────────── */}
            <div className="relative flex items-center justify-between px-4 md:px-5 py-3 md:py-4 border-b border-white/5 bg-[#0D1321]/90">
              <div className="absolute inset-0 bg-gradient-to-r from-[#4F9C8F]/10 to-[#D4A574]/10 pointer-events-none" />
              <div className="relative flex items-center gap-2.5 md:gap-3">
                <div className="w-9 h-9 md:w-10 md:h-10 rounded-xl bg-gradient-to-br from-[#4F9C8F] to-[#D4A574] flex items-center justify-center text-white font-black text-sm shadow-lg shadow-[#4F9C8F]/20">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M12 8V4H8" />
                    <rect x="4" y="8" width="16" height="12" rx="2" />
                    <path d="M2 14h2M20 14h2" />
                    <circle cx="9" cy="13" r="1" fill="currentColor" />
                    <circle cx="15" cy="13" r="1" fill="currentColor" />
                    <path d="M9 17h6" />
                  </svg>
                </div>
                <div>
                  <h3 className="text-white font-bold text-xs md:text-sm tracking-wide flex items-center gap-1.5">
                    RoboArchitect AI
                    <span className="px-1.5 py-0.5 rounded bg-white/5 border border-white/10 text-[9px] text-[#4F9C8F] font-mono font-normal">
                      {isMobile ? '📱 Mobile' : '💻 PC'}
                    </span>
                  </h3>
                  <div className="flex items-center gap-1.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                    <p className="text-gray-400 text-[9px] md:text-[10px] font-mono tracking-wider">GPT OSS 120B • GROQ</p>
                  </div>
                </div>
              </div>

              <div className="relative flex items-center gap-2">
                {messages.length > 0 && (
                  <motion.button
                    onClick={clearChat}
                    className="p-2 rounded-lg hover:bg-white/5 text-gray-400 hover:text-[#EF4444] transition-colors"
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                    title="Clear chat"
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                      <polyline points="3 6 5 6 21 6" />
                      <path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2" />
                    </svg>
                  </motion.button>
                )}
                {/* On mobile, provide an explicit close button in the header */}
                {isMobile && (
                  <button
                    onClick={() => setIsOpen(false)}
                    className="px-2.5 py-1 rounded-lg bg-white/10 text-white text-xs font-mono hover:bg-white/20 transition-colors flex items-center gap-1"
                  >
                    ✕ Close
                  </button>
                )}
              </div>
            </div>

            {/* ── Budget Config Bar ──────────────────────────────────────── */}
            <div className="px-4 md:px-5 py-2.5 md:py-3 border-b border-white/5 bg-[#0A0F1A]/90">
              <div className="flex gap-2">
                <div className="flex-1 relative">
                  <span className="absolute left-3 top-1/2 -translate-y-1/2 text-[#4F9C8F] text-xs font-mono">₹</span>
                  <input
                    type="number"
                    placeholder="Budget (INR)"
                    value={budget}
                    onChange={(e) => setBudget(e.target.value)}
                    className="w-full bg-[#1a2235] border border-white/5 rounded-xl pl-7 pr-2 py-1.5 md:py-2 text-white text-xs md:text-sm font-mono placeholder:text-gray-500 outline-none focus:border-[#4F9C8F]/30 transition-colors"
                  />
                </div>
                <div className="flex-1">
                  <input
                    type="text"
                    placeholder="Robot type..."
                    value={robotType}
                    onChange={(e) => setRobotType(e.target.value)}
                    className="w-full bg-[#1a2235] border border-white/5 rounded-xl px-3 py-1.5 md:py-2 text-white text-xs md:text-sm font-mono placeholder:text-gray-500 outline-none focus:border-[#D4A574]/30 transition-colors"
                  />
                </div>
              </div>
            </div>

            {/* ── Messages Area ──────────────────────────────────────────── */}
            <div className="flex-1 overflow-y-auto px-4 md:px-5 py-3 md:py-4 space-y-4 scrollbar-thin">
              {!hasStarted ? (
                /* Welcome State */
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="flex flex-col items-center justify-center h-full text-center px-2 md:px-4 my-auto py-4"
                >
                  <motion.div
                    className="w-16 h-16 md:w-20 md:h-20 rounded-2xl bg-gradient-to-br from-[#4F9C8F]/20 to-[#D4A574]/20 border border-[#4F9C8F]/10 flex items-center justify-center mb-4 md:mb-6"
                    animate={{ y: [0, -8, 0] }}
                    transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
                  >
                    <span className="text-3xl md:text-4xl">🤖</span>
                  </motion.div>
                  <h3 className="text-white font-bold text-base md:text-lg mb-1 md:mb-2">
                    RoboArchitect <span className="text-[#4F9C8F]">AI</span>
                  </h3>
                  <p className="text-gray-400 text-xs md:text-sm mb-5 max-w-[300px] leading-relaxed">
                    Tell me your budget and what kind of robot you want to build. I&apos;ll recommend the optimal Indian component stack.
                  </p>

                  {/* Quick Prompts - Optimized grid for mobile screens */}
                  <div className={`grid ${isMobile ? 'grid-cols-1 gap-2' : 'grid-cols-2 gap-2'} w-full max-w-[340px]`}>
                    {QUICK_PROMPTS.map((qp) => (
                      <motion.button
                        key={qp.label}
                        onClick={() => {
                          sendMessage(qp.prompt);
                        }}
                        className="text-left px-3.5 py-2.5 rounded-xl bg-[#1a2235]/90 border border-white/10 hover:border-[#4F9C8F]/30 text-gray-300 hover:text-white text-xs font-mono transition-all duration-300 shadow-sm"
                        whileHover={{ scale: 1.02, y: -2 }}
                        whileTap={{ scale: 0.98 }}
                      >
                        {qp.label}
                      </motion.button>
                    ))}
                  </div>
                </motion.div>
              ) : (
                /* Messages */
                <>
                  {messages.map((msg, i) => (
                    <MessageBubble key={msg.id} message={msg} index={i} />
                  ))}
                  {isLoading && <TypingIndicator />}
                  {error && (
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="mx-auto max-w-[90%] bg-red-500/10 border border-red-500/20 rounded-xl px-4 py-3 text-center"
                    >
                      <p className="text-red-400 text-xs font-mono">{error}</p>
                      <button
                        onClick={() => setError(null)}
                        className="mt-2 text-red-400/60 hover:text-red-400 text-xs font-mono underline"
                      >
                        Dismiss
                      </button>
                    </motion.div>
                  )}
                  <div ref={messagesEndRef} />
                </>
              )}
            </div>

            {/* ── Input Area ─────────────────────────────────────────────── */}
            <div className="px-3 md:px-4 py-2.5 md:py-3 border-t border-white/10 bg-[#0A0F1A]/95">
              <div className="flex items-end gap-2">
                <div className="flex-1 relative">
                  <textarea
                    ref={inputRef}
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask about components, tools, or builds..."
                    rows={1}
                    className="w-full bg-[#1a2235] border border-white/10 rounded-2xl px-3.5 md:px-4 py-2.5 md:py-3 text-white text-xs md:text-sm placeholder:text-gray-500 outline-none focus:border-[#4F9C8F]/40 transition-colors resize-none"
                    style={{ maxHeight: '120px' }}
                    onInput={(e) => {
                      const target = e.target as HTMLTextAreaElement;
                      target.style.height = 'auto';
                      target.style.height = `${Math.min(target.scrollHeight, 120)}px`;
                    }}
                    disabled={isLoading}
                  />
                </div>
                <motion.button
                  onClick={() => sendMessage(input)}
                  disabled={!input.trim() || isLoading}
                  className="flex-shrink-0 w-10 h-10 md:w-11 md:h-11 rounded-xl bg-gradient-to-r from-[#4F9C8F] to-[#D4A574] text-white flex items-center justify-center disabled:opacity-30 disabled:cursor-not-allowed shadow-lg shadow-[#4F9C8F]/20"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.9 }}
                >
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M22 2L11 13M22 2l-7 20-4-9-9-4z" />
                  </svg>
                </motion.button>
              </div>
              <div className="flex items-center justify-center gap-2 mt-2">
                <p className="text-gray-500 text-[9px] md:text-[10px] font-mono tracking-wider">
                  Powered by Groq • GPT OSS 120B
                </p>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}

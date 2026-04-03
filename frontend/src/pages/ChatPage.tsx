import { useState, useEffect, useRef, useCallback } from 'react'
import { v4 as uuidv4 } from 'uuid'
import { Bot, Sparkles } from 'lucide-react'
import { Message } from '../types'
import { sendMessage, confirmAction, cancelAction, getHealth, getHistory } from '../api/agent'
import MessageBubble from '../components/Chat/MessageBubble'
import ChatInput from '../components/Chat/ChatInput'
import ConfirmationCard from '../components/Chat/ConfirmationCard'
import { useChat } from '../hooks/ChatContext'
import styles from './ChatPage.module.css'

export default function ChatPage() {
    const { activeThreadId, updateSessionTitle, sessions } = useChat()
    const [messages, setMessages] = useState<Message[]>([])
    // ... logic to load messages for activeThreadId if they existed would go here, 
    // but for now we rely on the backend checkpointer.
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [awaitingConfirm, setAwaitingConfirm] = useState(false)
    const [pendingToolCalls, setPendingToolCalls] = useState<string[]>([])
    const [pendingContent, setPendingContent] = useState('')
    const [confirmLoading, setConfirmLoading] = useState(false)
    const [isOnline, setIsOnline] = useState(false)
    const [historyLoading, setHistoryLoading] = useState(false)
    const scrollRef = useRef<HTMLDivElement>(null)

    // Scroll to bottom on new messages
    useEffect(() => {
        const el = scrollRef.current
        if (el) el.scrollTop = el.scrollHeight
    }, [messages, loading])

    // Check health on load
    useEffect(() => {
        const check = async () => {
            try {
                const h = await getHealth()
                setIsOnline(h.status === 'ok' && h.agent_ready)
            } catch {
                setIsOnline(false)
            }
        }
        check()
        const interval = setInterval(check, 10000)
        return () => clearInterval(interval)
    }, [])

    // Listen to clear chat from sidebar
    useEffect(() => {
        const handler = () => {
            setMessages([])
            setAwaitingConfirm(false)
            setPendingToolCalls([])
            setPendingContent('')
        }
        window.addEventListener('clear-chat', handler)
        return () => window.removeEventListener('clear-chat', handler)
    }, [])
    
    // FETCH HISTORY when activeThreadId changes
    useEffect(() => {
        const loadHistory = async () => {
            if (!activeThreadId) return
            
            setHistoryLoading(true)
            try {
                const history = await getHistory(activeThreadId)
                // Convert string timestamps back to Date objects if they exist
                const processed = history.map((m: any) => ({
                    ...m,
                    timestamp: m.timestamp ? new Date(m.timestamp) : new Date()
                }))
                setMessages(processed)
                
                // Clear any pending state from previous chat
                setAwaitingConfirm(false)
                setPendingToolCalls([])
                setPendingContent('')
            } catch (err) {
                console.error("Failed to load history:", err)
            } finally {
                setHistoryLoading(false)
            }
        }
        
        loadHistory()
    }, [activeThreadId])

    const addMessage = useCallback((msg: Omit<Message, 'id' | 'timestamp'>) => {
        setMessages((prev) => [
            ...prev,
            { ...msg, id: uuidv4(), timestamp: new Date() },
        ])
    }, [])

    const updateLastMessage = useCallback(
        (updates: Partial<Message>) => {
            setMessages((prev) => {
                const next = [...prev]
                const last = next[next.length - 1]
                if (last) next[next.length - 1] = { ...last, ...updates }
                return next
            })
        },
        []
    )

    const handleSubmit = async () => {
        const text = input.trim()
        if (!text || loading) return
        setInput('')

        addMessage({ role: 'user', content: text, status: 'SUCCESS' })

        // Show typing indicator
        const loadingId = uuidv4()
        setMessages((prev) => [
            ...prev,
            { id: loadingId, role: 'assistant', content: '', status: 'loading', timestamp: new Date() },
        ])
        setLoading(true)

        try {
            const res = await sendMessage(text, activeThreadId)

            // Update session title if it's the first message
            const currentSession = sessions.find(s => s.id === activeThreadId)
            if (currentSession && currentSession.title === 'New Conversation') {
                const newTitle = text.length > 30 ? text.substring(0, 27) + '...' : text
                updateSessionTitle(activeThreadId, newTitle, text)
            } else if (currentSession) {
                updateSessionTitle(activeThreadId, currentSession.title, text)
            }

            // Replace loading with real message
            setMessages((prev) =>
                prev.map((m) =>
                    m.id === loadingId
                        ? {
                            ...m,
                            content: res.content,
                            toolCalls: res.tool_calls,
                            status: res.status,
                        }
                        : m
                )
            )

            if (res.status === 'INTERRUPT') {
                setAwaitingConfirm(true)
                setPendingContent(res.content)
                setPendingToolCalls(res.tool_calls)
            }
        } catch (err: unknown) {
            setMessages((prev) =>
                prev.map((m) =>
                    m.id === loadingId
                        ? {
                            ...m,
                            content: `⚠️ Error: ${err instanceof Error ? err.message : 'Could not reach the backend. Make sure FastAPI is running.'}`,
                            status: 'SUCCESS',
                        }
                        : m
                )
            )
        } finally {
            setLoading(false)
        }
    }

    const handleConfirm = async () => {
        setConfirmLoading(true)
        setAwaitingConfirm(false)

        const loadingId = uuidv4()
        setMessages((prev) => [
            ...prev,
            { id: loadingId, role: 'assistant', content: '', status: 'loading', timestamp: new Date() },
        ])

        try {
            const res = await confirmAction(activeThreadId)
            setMessages((prev) =>
                prev.map((m) =>
                    m.id === loadingId
                        ? { ...m, content: res.content, toolCalls: res.tool_calls, status: res.status }
                        : m
                )
            )
            if (res.status === 'INTERRUPT') {
                setAwaitingConfirm(true)
                setPendingContent(res.content)
                setPendingToolCalls(res.tool_calls)
            }
        } catch (err: unknown) {
            setMessages((prev) =>
                prev.map((m) =>
                    m.id === loadingId
                        ? { ...m, content: `⚠️ Failed to execute action: ${err instanceof Error ? err.message : 'Unknown error'}`, status: 'SUCCESS' }
                        : m
                )
            )
        } finally {
            setConfirmLoading(false)
        }
    }

    const handleCancel = async () => {
        setAwaitingConfirm(false)
        setLoading(true)

        const loadingId = uuidv4()
        setMessages((prev) => [
            ...prev,
            { id: loadingId, role: 'assistant', content: '', status: 'loading', timestamp: new Date() },
        ])

        try {
            const res = await cancelAction(activeThreadId)
            setMessages((prev) =>
                prev.map((m) =>
                    m.id === loadingId
                        ? { ...m, content: res.content, status: res.status }
                        : m
                )
            )
        } catch {
            setMessages((prev) =>
                prev.map((m) =>
                    m.id === loadingId
                        ? { ...m, content: 'Action cancelled.', status: 'SUCCESS' }
                        : m
                )
            )
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className={styles.page}>
            {/* Header */}
            <header className={styles.header}>
                <div className={styles.headerLeft}>
                    <div className={styles.headerIcon}>
                        <Bot size={18} />
                    </div>
                    <div>
                        <h1 className={styles.headerTitle}>ProAgent</h1>
                        <p className={styles.headerSub}>Powered by Google Gemini 2.5 Flash &amp; LangGraph</p>
                    </div>
                </div>
                <div className={styles.headerRight}>
                    <span className={`badge ${isOnline ? 'badge-success' : 'badge-danger'}`}>
                        <span className={`status-dot ${isOnline ? 'connected' : 'error'}`} />
                        {isOnline ? 'Connected' : 'Offline'}
                    </span>
                </div>
            </header>

            {/* Messages */}
            <div className={styles.messages} ref={scrollRef}>
                {historyLoading ? (
                    <div className={styles.empty}>
                        <div className="loading-spinner" style={{ width: '40px', height: '40px' }} />
                        <p>Loading conversation...</p>
                    </div>
                ) : messages.length === 0 ? (
                    <div className={styles.empty}>
                        <div className={styles.emptyIcon}>
                            <Sparkles size={28} />
                        </div>
                        <h2>How can I help you today?</h2>
                        <p>Ask me to check emails, schedule meetings, search your inbox, or manage your calendar.</p>
                        <div className={styles.suggestions}>
                            {[
                                '📧 Check my unread emails',
                                '📅 Schedule a meeting tomorrow at 2pm',
                                '🔍 Search emails from my boss',
                                '🕒 What time is it right now?',
                            ].map((s) => (
                                <button
                                    key={s}
                                    className={styles.suggestion}
                                    onClick={() => { setInput(s); }}
                                >
                                    {s}
                                </button>
                            ))}
                        </div>
                    </div>
                ) : (
                    <div className={styles.messageList}>
                        {messages.map((msg) => (
                            <MessageBubble key={msg.id} message={msg} />
                        ))}
                    </div>
                )}
            </div>

            {/* Confirmation Card */}
            {awaitingConfirm && (
                <div className={styles.confirmArea}>
                    <ConfirmationCard
                        content={pendingContent}
                        toolCalls={pendingToolCalls}
                        onConfirm={handleConfirm}
                        onCancel={handleCancel}
                        loading={confirmLoading}
                    />
                </div>
            )}

            {/* Chat Input */}
            <ChatInput
                value={input}
                onChange={setInput}
                onSubmit={handleSubmit}
                loading={loading}
                disabled={awaitingConfirm}
            />
        </div>
    )
}

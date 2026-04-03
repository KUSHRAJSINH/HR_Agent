import { useState, useEffect } from 'react'
import { v4 as uuidv4 } from 'uuid'
import { ChatSession } from '../types'

const STORAGE_KEY = 'proagent_chat_sessions'
const ACTIVE_THREAD_KEY = 'proagent_active_thread'

export function useChatSessions() {
    const [sessions, setSessions] = useState<ChatSession[]>([])
    const [activeThreadId, setActiveThreadId] = useState<string>('default')

    // Load from local storage
    useEffect(() => {
        const stored = localStorage.getItem(STORAGE_KEY)
        if (stored) {
            try {
                const parsed = JSON.parse(stored)
                setSessions(parsed.map((s: any) => ({ ...s, updatedAt: new Date(s.updatedAt) })))
            } catch (e) {
                console.error("Failed to parse sessions", e)
            }
        } else {
            // Default first session
            const initial: ChatSession = {
                id: 'default',
                title: 'Default Chat',
                updatedAt: new Date()
            }
            setSessions([initial])
            localStorage.setItem(STORAGE_KEY, JSON.stringify([initial]))
        }

        const activeId = localStorage.getItem(ACTIVE_THREAD_KEY)
        if (activeId) {
            setActiveThreadId(activeId)
        }
    }, [])

    // Persist active thread
    useEffect(() => {
        localStorage.setItem(ACTIVE_THREAD_KEY, activeThreadId)
    }, [activeThreadId])

    const createNewChat = () => {
        const id = uuidv4()
        const newSession: ChatSession = {
            id,
            title: 'New Conversation',
            updatedAt: new Date()
        }
        const updated = [newSession, ...sessions]
        setSessions(updated)
        setActiveThreadId(id)
        localStorage.setItem(STORAGE_KEY, JSON.stringify(updated))
        return id
    }

    const updateSessionTitle = (id: string, title: string, lastMsg?: string) => {
        const updated = sessions.map(s => 
            s.id === id ? { ...s, title, lastMessage: lastMsg, updatedAt: new Date() } : s
        )
        setSessions(updated)
        localStorage.setItem(STORAGE_KEY, JSON.stringify(updated))
    }

    const deleteSession = (id: string) => {
        const updated = sessions.filter(s => s.id !== id)
        setSessions(updated)
        localStorage.setItem(STORAGE_KEY, JSON.stringify(updated))
        if (activeThreadId === id) {
            setActiveThreadId(updated[0]?.id || 'default')
        }
    }

    return {
        sessions,
        activeThreadId,
        setActiveThreadId,
        createNewChat,
        updateSessionTitle,
        deleteSession
    }
}

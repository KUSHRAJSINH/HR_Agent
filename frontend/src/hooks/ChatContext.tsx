import React, { createContext, useContext, ReactNode } from 'react'
import { ChatSession } from '../types'
import { useChatSessions } from '../hooks/useChatSessions'

interface ChatContextType {
    sessions: ChatSession[]
    activeThreadId: string
    setActiveThreadId: (id: string) => void
    createNewChat: () => string
    updateSessionTitle: (id: string, title: string, lastMsg?: string) => void
    deleteSession: (id: string) => void
}

const ChatContext = createContext<ChatContextType | undefined>(undefined)

export function ChatProvider({ children }: { children: ReactNode }) {
    const chatData = useChatSessions()
    
    return (
        <ChatContext.Provider value={chatData}>
            {children}
        </ChatContext.Provider>
    )
}

export function useChat() {
    const context = useContext(ChatContext)
    if (context === undefined) {
        throw new Error('useChat must be used within a ChatProvider')
    }
    return context
}

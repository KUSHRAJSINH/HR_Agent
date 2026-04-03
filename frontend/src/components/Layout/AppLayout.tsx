import { ReactNode, useState, useEffect } from 'react'
import Sidebar from '../Sidebar/Sidebar'
import { clearHistory } from '../../api/agent'
import { useChat } from '../../hooks/ChatContext'
import styles from './AppLayout.module.css'

interface AppLayoutProps {
    children: ReactNode
}

export default function AppLayout({ children }: AppLayoutProps) {
    const [clearing, setClearing] = useState(false)

    const { 
        sessions, 
        activeThreadId, 
        setActiveThreadId, 
        createNewChat, 
        deleteSession 
    } = useChat()

    const handleClearChat = async () => {
        if (clearing) return
        setClearing(true)
        try {
            await clearHistory(activeThreadId)
            // Dispatch a custom event so ChatPage can reset its state
            window.dispatchEvent(new CustomEvent('clear-chat'))
        } catch (err) {
            console.error('Failed to clear chat:', err)
        } finally {
            setClearing(false)
        }
    }

    const handleNewChat = () => {
        const newId = createNewChat()
        // Force reset ChatPage
        window.dispatchEvent(new CustomEvent('clear-chat'))
    }

    return (
        <div className={styles.layout}>
            <Sidebar 
                onClearChat={handleClearChat} 
                sessions={sessions}
                activeThreadId={activeThreadId}
                onSelectChat={(id) => {
                    setActiveThreadId(id);
                    window.dispatchEvent(new CustomEvent('clear-chat'));
                }}
                onNewChat={handleNewChat}
                onDeleteChat={deleteSession}
            />
            <main className={styles.main}>
                {children}
            </main>
        </div>
    )
}

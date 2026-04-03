import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import {
    MessageSquare,
    Plug,
    Settings,
    ChevronLeft,
    ChevronRight,
    Zap,
    Trash2,
} from 'lucide-react'
import styles from './Sidebar.module.css'

import { ChatSession } from '../../types'

interface SidebarProps {
    onClearChat: () => void
    sessions: ChatSession[]
    activeThreadId: string
    onSelectChat: (id: string) => void
    onNewChat: () => void
    onDeleteChat: (id: string) => void
}

const navItems = [
    { to: '/chat', icon: MessageSquare, label: 'Chat' },
    { to: '/connectors', icon: Plug, label: 'Connectors' },
    { to: '/settings', icon: Settings, label: 'Settings' },
]

export default function Sidebar({
    onClearChat,
    sessions,
    activeThreadId,
    onSelectChat,
    onNewChat,
    onDeleteChat
}: SidebarProps) {
    const [collapsed, setCollapsed] = useState(false)

    return (
        <aside className={`${styles.sidebar} ${collapsed ? styles.collapsed : ''}`}>
            {/* Logo */}
            <div className={styles.logo}>
                <div className={styles.logoIcon}>
                    <Zap size={18} />
                </div>
                {!collapsed && (
                    <div className={styles.logoText}>
                        <span className="gradient-text">ProAgent</span>
                        <span className={styles.logoSub}>Personal AI</span>
                    </div>
                )}
            </div>

            <hr className="divider" />

            {/* Navigation */}
            <nav className={styles.nav}>
                {navItems.map(({ to, icon: Icon, label }) => (
                    <NavLink
                        key={to}
                        to={to}
                        className={({ isActive }) =>
                            `${styles.navItem} ${isActive ? styles.active : ''}`
                        }
                        title={collapsed ? label : undefined}
                    >
                        <Icon size={18} className={styles.navIcon} />
                        {!collapsed && <span>{label}</span>}
                    </NavLink>
                ))}
            </nav>

            {!collapsed && (
                <div className={styles.sessionsSection}>
                    <button className={styles.newChatBtn} onClick={onNewChat}>
                        <Zap size={14} />
                        <span>New Chat</span>
                    </button>

                    <div className={styles.sessionsList}>
                        <h3 className={styles.listTitle}>Recent</h3>
                        {sessions.map(s => (
                            <div
                                key={s.id}
                                className={`${styles.sessionItem} ${activeThreadId === s.id ? styles.activeSession : ''}`}
                                onClick={() => onSelectChat(s.id)}
                            >
                                <MessageSquare size={14} />
                                <span className={styles.sessionTitle}>{s.title}</span>
                                <Trash2
                                    size={12}
                                    className={styles.deleteSessionIcon}
                                    onClick={(e) => {
                                        e.stopPropagation();
                                        onDeleteChat(s.id);
                                    }}
                                />
                            </div>
                        ))}
                    </div>
                </div>
            )}

            <div className={styles.spacer} />

            {/* Clear Chat */}
            <button
                className={`${styles.clearBtn} ${collapsed ? styles.clearBtnCollapsed : ''}`}
                onClick={onClearChat}
                title="Clear Chat History"
            >
                <Trash2 size={16} />
                {!collapsed && <span>Clear Chat</span>}
            </button>

            {/* Collapse toggle */}
            <button
                className={styles.collapseBtn}
                onClick={() => setCollapsed(!collapsed)}
                title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            >
                {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
            </button>
        </aside>
    )
}

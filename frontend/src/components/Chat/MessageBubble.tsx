import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism'
import { Bot, User, Wrench } from 'lucide-react'
import { Message } from '../../types'
import TypingIndicator from './TypingIndicator'
import styles from './MessageBubble.module.css'

interface MessageBubbleProps {
    message: Message
}

export default function MessageBubble({ message }: MessageBubbleProps) {
    const isUser = message.role === 'user'
    const isLoading = message.status === 'loading'

    return (
        <div className={`${styles.wrapper} ${isUser ? styles.userWrapper : styles.assistantWrapper}`}>
            {/* Avatar */}
            <div className={`${styles.avatar} ${isUser ? styles.userAvatar : styles.assistantAvatar}`}>
                {isUser ? <User size={15} /> : <Bot size={15} />}
            </div>

            <div className={styles.bubbleCol}>
                {/* Tool calls badge */}
                {message.toolCalls && message.toolCalls.length > 0 && (
                    <div className={styles.toolBadges}>
                        {message.toolCalls.map((tool) => (
                            <span key={tool} className={`badge badge-purple ${styles.toolBadge}`}>
                                <Wrench size={10} />
                                {tool}
                            </span>
                        ))}
                    </div>
                )}

                {/* Bubble */}
                <div className={`${styles.bubble} ${isUser ? styles.userBubble : styles.assistantBubble}`}>
                    {isLoading ? (
                        <TypingIndicator />
                    ) : isUser ? (
                        <p className={styles.userText}>{message.content}</p>
                    ) : (
                        <div className={styles.markdownBody}>
                            <ReactMarkdown
                                remarkPlugins={[remarkGfm]}
                                components={{
                                    code({ className, children, ...props }) {
                                        const match = /language-(\w+)/.exec(className || '')
                                        const isInline = !match
                                        return isInline ? (
                                            <code className={styles.inlineCode} {...props}>
                                                {children}
                                            </code>
                                        ) : (
                                            <SyntaxHighlighter
                                                style={oneDark}
                                                language={match[1]}
                                                PreTag="div"
                                                customStyle={{
                                                    borderRadius: '8px',
                                                    margin: '8px 0',
                                                    fontSize: '12.5px',
                                                    background: 'rgba(0,0,0,0.4)',
                                                    border: '1px solid rgba(255,255,255,0.08)',
                                                }}
                                            >
                                                {String(children).replace(/\n$/, '')}
                                            </SyntaxHighlighter>
                                        )
                                    },
                                    table({ children }) {
                                        return <div className={styles.tableWrapper}><table>{children}</table></div>
                                    },
                                    blockquote({ children }) {
                                        return <blockquote className={styles.blockquote}>{children}</blockquote>
                                    },
                                }}
                            >
                                {message.content}
                            </ReactMarkdown>
                        </div>
                    )}
                </div>

                {/* Timestamp */}
                <span className={styles.timestamp}>
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
            </div>
        </div>
    )
}

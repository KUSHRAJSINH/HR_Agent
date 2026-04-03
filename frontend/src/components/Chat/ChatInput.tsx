import { useRef, useEffect, KeyboardEvent, FormEvent } from 'react'
import { Send, Loader2, Paperclip } from 'lucide-react'
import styles from './ChatInput.module.css'

interface ChatInputProps {
    value: string
    onChange: (v: string) => void
    onSubmit: () => void
    loading: boolean
    disabled?: boolean
}

export default function ChatInput({
    value,
    onChange,
    onSubmit,
    loading,
    disabled = false,
}: ChatInputProps) {
    const ref = useRef<HTMLTextAreaElement>(null)
    const fileInputRef = useRef<HTMLInputElement>(null)

    // Auto-resize textarea
    useEffect(() => {
        const el = ref.current
        if (!el) return
        el.style.height = 'auto'
        el.style.height = Math.min(el.scrollHeight, 180) + 'px'
    }, [value])

    const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            if (!loading && value.trim() && !disabled) {
                onSubmit()
            }
        }
    }

    const handleFormSubmit = (e: FormEvent) => {
        e.preventDefault()
        if (!loading && value.trim() && !disabled) {
            onSubmit()
        }
    }

    const handleFileClick = () => {
        fileInputRef.current?.click()
    }

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0]
        if (file) {
            // For now just add a mention in the text to show it's "selected"
            onChange(value + ` [Attached: ${file.name}] `)
        }
    }

    const canSend = !loading && !!value.trim() && !disabled

    return (
        <div className={styles.container}>
            <form onSubmit={handleFormSubmit} className={styles.form}>
                <div className={styles.inputWrapper}>
                    <button
                        type="button"
                        className={styles.fileBtn}
                        onClick={handleFileClick}
                        title="Upload file"
                        disabled={loading || disabled}
                    >
                        <Paperclip size={18} />
                    </button>
                    <input
                        type="file"
                        ref={fileInputRef}
                        style={{ display: 'none' }}
                        onChange={handleFileChange}
                    />
                    <textarea
                        ref={ref}
                        className={styles.textarea}
                        value={value}
                        onChange={(e) => onChange(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder="Message ProAgent... (Enter to send, Shift+Enter for newline)"
                        disabled={loading || disabled}
                        rows={1}
                    />
                    <button
                        type="submit"
                        className={styles.sendBtn}
                        disabled={!canSend}
                        title="Send message"
                        aria-label="Send message"
                    >
                        {loading ? (
                            <Loader2 size={18} className={styles.spinner} />
                        ) : (
                            <Send size={18} />
                        )}
                    </button>
                </div>
            </form>
            <p className={styles.hint}>
                ProAgent may make mistakes. Verify sensitive actions before confirming.
            </p>
        </div>
    )
}

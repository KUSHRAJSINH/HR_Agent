import { CheckCircle, XCircle, AlertTriangle, Wrench } from 'lucide-react'
import styles from './ConfirmationCard.module.css'

interface ConfirmationCardProps {
    content: string
    toolCalls: string[]
    onConfirm: () => void
    onCancel: () => void
    loading?: boolean
}

export default function ConfirmationCard({
    content,
    toolCalls,
    onConfirm,
    onCancel,
    loading = false,
}: ConfirmationCardProps) {
    return (
        <div className={styles.card}>
            <div className={styles.header}>
                <div className={styles.iconWrap}>
                    <AlertTriangle size={18} />
                </div>
                <div>
                    <h3 className={styles.title}>Sensitive Action Requires Confirmation</h3>
                    <p className={styles.subtitle}>The agent wants to execute the following action</p>
                </div>
            </div>

            {toolCalls.length > 0 && (
                <div className={styles.toolsRow}>
                    {toolCalls.map((t) => (
                        <span key={t} className={`badge badge-warning ${styles.toolBadge}`}>
                            <Wrench size={11} />
                            {t}
                        </span>
                    ))}
                </div>
            )}

            <div className={styles.preview}>
                <p>{content}</p>
            </div>

            <div className={styles.actions}>
                <button
                    className={`btn btn-danger ${styles.cancelBtn}`}
                    onClick={onCancel}
                    disabled={loading}
                >
                    <XCircle size={15} />
                    Cancel
                </button>
                <button
                    className={`btn btn-primary ${styles.confirmBtn}`}
                    onClick={onConfirm}
                    disabled={loading}
                >
                    <CheckCircle size={15} />
                    {loading ? 'Executing...' : 'Confirm & Execute'}
                </button>
            </div>
        </div>
    )
}

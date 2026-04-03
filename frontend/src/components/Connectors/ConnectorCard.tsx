import { Trash2, Terminal, Plug2 } from 'lucide-react'
import { Connector } from '../../types'
import styles from './ConnectorCard.module.css'

interface ConnectorCardProps {
    connector: Connector
    onRemove: () => void
}

const STATUS_LABELS: Record<string, string> = {
    connected: 'Connected',
    pending: 'Pending',
    error: 'Error',
}

export default function ConnectorCard({ connector, onRemove }: ConnectorCardProps) {
    return (
        <div className={styles.card}>
            <div className={styles.header}>
                <div className={styles.iconWrap}>
                    <Plug2 size={17} />
                </div>
                <div className={styles.info}>
                    <h3 className={styles.name}>{connector.name}</h3>
                    <span className={`badge badge-${connector.status === 'connected' ? 'success' : connector.status === 'error' ? 'danger' : 'warning'}`}>
                        <span className={`status-dot ${connector.status}`} />
                        {STATUS_LABELS[connector.status] ?? connector.status}
                    </span>
                </div>
            </div>

            <div className={styles.details}>
                <div className={styles.detailCard}>
                    <div className={styles.detailHeader}>
                        <Terminal size={12} className={styles.detailIcon} />
                        <span className={styles.detailLabel}>Command</span>
                    </div>
                    <code className={styles.command}>{connector.command} {connector.args.join(' ')}</code>
                </div>
                
                <div className={styles.detailRow}>
                    <span className={styles.detailLabelSmall}>Transport:</span>
                    <span className={styles.detailValueSmall}>{connector.transport}</span>
                </div>
            </div>

            {connector.tools.length > 0 && (
                <div className={styles.tools}>
                    <p className={styles.toolsLabel}>Available Tools ({connector.tools.length})</p>
                    <div className={styles.toolsList}>
                        {connector.tools.slice(0, 4).map((t) => (
                            <span key={t} className="badge badge-purple" style={{ fontSize: '10px' }}>{t}</span>
                        ))}
                        {connector.tools.length > 4 && (
                            <span className="badge badge-info" style={{ fontSize: '10px' }}>
                                +{connector.tools.length - 4}
                            </span>
                        )}
                    </div>
                </div>
            )}

            <div className={styles.footer}>
                <button
                    className={styles.removeBtn}
                    onClick={onRemove}
                    title="Remove connector"
                >
                    <Trash2 size={13} />
                    <span>Disconnect</span>
                </button>
            </div>
        </div>
    )
}

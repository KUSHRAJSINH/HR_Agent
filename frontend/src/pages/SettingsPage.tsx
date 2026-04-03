import { useEffect, useState } from 'react'
import { Settings, Zap } from 'lucide-react'
import { getHealth, getTools } from '../api/agent'
import styles from './SettingsPage.module.css'

export default function SettingsPage() {
    const [health, setHealth] = useState<{ status: string; agent_ready: boolean } | null>(null)
    const [tools, setTools] = useState<string[]>([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        const load = async () => {
            try {
                const [h, t] = await Promise.all([getHealth(), getTools()])
                setHealth(h)
                setTools(t)
            } catch {
                setHealth(null)
            } finally {
                setLoading(false)
            }
        }
        load()
    }, [])

    return (
        <div className={styles.page}>
            <div className={styles.header}>
                <Settings size={22} className={styles.headerIcon} />
                <div>
                    <h1>Settings</h1>
                    <p>Agent configuration and system information</p>
                </div>
            </div>

            {/* Health Status */}
            <div className={styles.section}>
                <h2 className={styles.sectionTitle}>System Status</h2>
                <div className={styles.statusCard}>
                    {loading ? (
                        <p className={styles.loadingText}>Checking backend...</p>
                    ) : (
                        <>
                            <div className={styles.statusRow}>
                                <span className={styles.statusLabel}>Backend API</span>
                                <span className={`badge ${health ? 'badge-success' : 'badge-danger'}`}>
                                    <span className={`status-dot ${health ? 'connected' : 'error'}`} />
                                    {health ? 'Online' : 'Offline'}
                                </span>
                            </div>
                            <div className={styles.statusRow}>
                                <span className={styles.statusLabel}>Agent Ready</span>
                                <span className={`badge ${health?.agent_ready ? 'badge-success' : 'badge-warning'}`}>
                                    <span className={`status-dot ${health?.agent_ready ? 'connected' : 'pending'}`} />
                                    {health?.agent_ready ? 'Ready' : 'Initializing...'}
                                </span>
                            </div>
                        </>
                    )}
                </div>
            </div>
        </div>
    )
}

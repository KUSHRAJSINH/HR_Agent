import { useState } from 'react'
import { X, Plus, Minus } from 'lucide-react'
import { ConnectorCreate } from '../../types'
import styles from './AddConnectorModal.module.css'

interface AddConnectorModalProps {
    onAdd: (data: ConnectorCreate) => Promise<void>
    onClose: () => void
}

export default function AddConnectorModal({ onAdd, onClose }: AddConnectorModalProps) {
    const [name, setName] = useState('')
    const [command, setCommand] = useState('python')
    const [args, setArgs] = useState(['server.py'])
    const [transport, setTransport] = useState('stdio')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const addArg = () => setArgs((prev) => [...prev, ''])
    const removeArg = (i: number) => setArgs((prev) => prev.filter((_, idx) => idx !== i))
    const updateArg = (i: number, val: string) =>
        setArgs((prev) => prev.map((a, idx) => (idx === i ? val : a)))

    const handleSubmit = async () => {
        if (!name.trim() || !command.trim()) {
            setError('Name and Command are required')
            return
        }
        setLoading(true)
        setError(null)
        try {
            await onAdd({
                name: name.trim(),
                command: command.trim(),
                args: args.filter((a) => a.trim() !== ''),
                transport,
            })
        } catch (e) {
            setError(e instanceof Error ? e.message : 'Failed to add connector')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="modal-overlay" onClick={(e) => e.target === e.currentTarget && onClose()}>
            <div className="modal">
                <div className="modal-header">
                    <h2 style={{ fontSize: '1rem', margin: 0 }}>Add MCP Connector</h2>
                    <button className="btn-icon" onClick={onClose}>
                        <X size={18} />
                    </button>
                </div>

                {error && (
                    <div className={styles.error}>
                        <span>{error}</span>
                    </div>
                )}

                <div className={styles.fields}>
                    <div className={styles.field}>
                        <label className={styles.label}>Connector Name *</label>
                        <input
                            className="input"
                            placeholder="e.g. My MCP Server"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                        />
                    </div>

                    <div className={styles.field}>
                        <label className={styles.label}>Command *</label>
                        <input
                            className="input"
                            placeholder="e.g. python, node, npx"
                            value={command}
                            onChange={(e) => setCommand(e.target.value)}
                        />
                    </div>

                    <div className={styles.field}>
                        <label className={styles.label}>Arguments</label>
                        {args.map((arg, i) => (
                            <div key={i} className={styles.argRow}>
                                <input
                                    className="input"
                                    placeholder={`Arg ${i + 1}`}
                                    value={arg}
                                    onChange={(e) => updateArg(i, e.target.value)}
                                />
                                <button
                                    className="btn-icon"
                                    onClick={() => removeArg(i)}
                                    disabled={args.length === 1}
                                >
                                    <Minus size={15} />
                                </button>
                            </div>
                        ))}
                        <button className={`btn btn-ghost ${styles.addArgBtn}`} onClick={addArg}>
                            <Plus size={14} />
                            Add Argument
                        </button>
                    </div>

                    <div className={styles.field}>
                        <label className={styles.label}>Transport</label>
                        <select
                            className={`input ${styles.select}`}
                            value={transport}
                            onChange={(e) => setTransport(e.target.value)}
                        >
                            <option value="stdio">stdio</option>
                            <option value="sse">SSE (HTTP)</option>
                            <option value="websocket">WebSocket</option>
                        </select>
                    </div>
                </div>

                <div className={styles.footer}>
                    <button className="btn btn-ghost" onClick={onClose} disabled={loading}>
                        Cancel
                    </button>
                    <button className="btn btn-primary" onClick={handleSubmit} disabled={loading}>
                        {loading ? 'Adding...' : 'Add Connector'}
                    </button>
                </div>
            </div>
        </div>
    )
}

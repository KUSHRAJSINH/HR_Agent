import { useEffect, useState } from 'react'
import { Plus, RefreshCw, Plug, Wrench, ShoppingBag } from 'lucide-react'
import { Connector, ConnectorCatalog, ConnectorCreate } from '../types'
import { getConnectors, addConnector, removeConnector, getMCPCatalog } from '../api/agent'
import ConnectorCard from '../components/Connectors/ConnectorCard'
import AddConnectorModal from '../components/Connectors/AddConnectorModal'
import styles from './ConnectorsPage.module.css'

export default function ConnectorsPage() {
    const [connectors, setConnectors] = useState<Connector[]>([])
    const [catalog, setCatalog] = useState<ConnectorCatalog[]>([])
    const [loading, setLoading] = useState(true)
    const [refreshing, setRefreshing] = useState(false)
    const [showModal, setShowModal] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const fetchData = async (silent = false) => {
        if (!silent) setLoading(true)
        else setRefreshing(true)
        setError(null)
        try {
            const [conns, cat] = await Promise.all([getConnectors(), getMCPCatalog()])
            setConnectors(conns)
            setCatalog(cat)
        } catch (e) {
            setError('Failed to load connectors. Ensure the backend is running.')
        } finally {
            setLoading(false)
            setRefreshing(false)
        }
    }

    useEffect(() => { fetchData() }, [])

    const handleAdd = async (data: ConnectorCreate) => {
        const conn = await addConnector(data)
        setConnectors((prev) => [...prev, conn])
        setShowModal(false)
    }

    const handleCatalogAdd = async (item: ConnectorCatalog) => {
        try {
            const conn = await addConnector({
                name: item.name,
                command: item.command,
                args: item.args,
                transport: item.transport
            })
            setConnectors((prev) => [...prev, conn])
        } catch (err) {
            alert('Failed to connect to catalog server: ' + (err instanceof Error ? err.message : 'Unknown error'))
        }
    }

    const handleRemove = async (id: string) => {
        if (!window.confirm('Remove this connector?')) return
        await removeConnector(id)
        setConnectors((prev) => prev.filter((c) => c.id !== id))
    }

    const allTools = connectors.flatMap((c) => c.tools)

    return (
        <div className={styles.page}>
            {/* Header */}
            <div className={styles.header}>
                <div className={styles.headerLeft}>
                    <Plug size={22} className={styles.headerIcon} />
                    <div>
                        <h1>MCP Connectors</h1>
                        <p>Manage Model Context Protocol server connections</p>
                    </div>
                </div>
                <div className={styles.headerActions}>
                    <button
                        className="btn btn-ghost"
                        onClick={() => fetchData(true)}
                        disabled={refreshing}
                    >
                        <RefreshCw size={15} className={refreshing ? styles.spinning : ''} />
                        Refresh
                    </button>
                    <button className="btn btn-primary" onClick={() => setShowModal(true)}>
                        <Plus size={16} />
                        Add Connector
                    </button>
                </div>
            </div>

            {/* Stats bar */}
            <div className={styles.statsBar}>
                <div className={styles.stat}>
                    <span className={styles.statNum}>{connectors.length}</span>
                    <span className={styles.statLabel}>Total Connectors</span>
                </div>
                <div className={styles.stat}>
                    <span className={styles.statNum}>
                        {connectors.filter((c) => c.status === 'connected').length}
                    </span>
                    <span className={styles.statLabel}>Connected</span>
                </div>
                <div className={styles.stat}>
                    <span className={styles.statNum}>{allTools.length}</span>
                    <span className={styles.statLabel}>Available Tools</span>
                </div>
            </div>

            {/* Content */}
            {loading ? (
                <div className={styles.loading}>
                    <div className={styles.spinner} />
                    <p>Loading connectors...</p>
                </div>
            ) : error ? (
                <div className={styles.error}>
                    <p>{error}</p>
                    <button className="btn btn-ghost" onClick={() => fetchData()}>
                        Retry
                    </button>
                </div>
            ) : (
                <>
                    <div className={styles.sectionHeader}>
                        <Plug size={18} />
                        <h2>Active Connectors</h2>
                    </div>
                    <div className={styles.grid}>
                        {connectors.length > 0 ? (
                            connectors.map((conn) => (
                                <ConnectorCard
                                    key={conn.id}
                                    connector={conn}
                                    onRemove={() => handleRemove(conn.id)}
                                />
                            ))
                        ) : (
                            <div className={styles.emptyConnectors}>
                                No connectors active. Add one from the marketplace below!
                            </div>
                        )}
                    </div>

                    {/* Marketplace / Catalog */}
                    <div className={styles.sectionHeader} style={{ marginTop: '3rem' }}>
                        <ShoppingBag size={18} />
                        <h2>MCP Marketplace</h2>
                    </div>
                    <div className={styles.catalogGrid}>
                        {catalog.map((item) => {
                            const isInstalled = connectors.some(c => c.name === item.name);
                            return (
                                <div key={item.id} className={styles.catalogCard}>
                                    <div className={styles.catalogHeader}>
                                        <div className={styles.catalogIcon}>
                                            <ShoppingBag size={16} />
                                        </div>
                                        <div>
                                            <h3 className={styles.catalogName}>{item.name}</h3>
                                            <span className={styles.catalogTransport}>{item.transport}</span>
                                        </div>
                                    </div>
                                    <p className={styles.catalogDesc}>{item.description}</p>
                                    <button
                                        className={`btn ${isInstalled ? 'btn-ghost' : 'btn-primary'} btn-sm`}
                                        onClick={() => !isInstalled && handleCatalogAdd(item)}
                                        disabled={isInstalled}
                                        style={{ width: '100%', marginTop: 'auto' }}
                                    >
                                        {isInstalled ? 'Connected' : 'Connect'}
                                    </button>
                                </div>
                            );
                        })}
                    </div>

                    {/* Tools list */}
                    {allTools.length > 0 && (
                        <div className={styles.toolsSection}>
                            <div className={styles.toolsSectionHeader}>
                                <Wrench size={16} />
                                <h3>All Available Tools ({allTools.length})</h3>
                            </div>
                            <div className={styles.toolsGrid}>
                                {allTools.map((tool) => (
                                    <span key={tool} className="badge badge-purple">
                                        {tool}
                                    </span>
                                ))}
                            </div>
                        </div>
                    )}
                </>
            )}

            {showModal && (
                <AddConnectorModal
                    onAdd={handleAdd}
                    onClose={() => setShowModal(false)}
                />
            )}
        </div>
    )
}

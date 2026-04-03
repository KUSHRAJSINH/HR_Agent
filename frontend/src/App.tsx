import { Routes, Route, Navigate } from 'react-router-dom'
import AppLayout from './components/Layout/AppLayout'
import ChatPage from './pages/ChatPage'
import ConnectorsPage from './pages/ConnectorsPage'
import SettingsPage from './pages/SettingsPage'
import { ChatProvider } from './hooks/ChatContext'

function App() {
    return (
        <ChatProvider>
            <AppLayout>
                <Routes>
                    <Route path="/" element={<Navigate to="/chat" replace />} />
                    <Route path="/chat" element={<ChatPage />} />
                    <Route path="/connectors" element={<ConnectorsPage />} />
                    <Route path="/settings" element={<SettingsPage />} />
                </Routes>
            </AppLayout>
        </ChatProvider>
    )
}

export default App

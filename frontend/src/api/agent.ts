import axios from 'axios';
import { ChatResponse, Connector, ConnectorCatalog, ConnectorCreate } from '../types';

const api = axios.create({
    baseURL: '/api',
    headers: { 'Content-Type': 'application/json' },
    timeout: 60000,
});

// --- Chat ---
export const sendMessage = async (
    message: string,
    threadId: string = 'default'
): Promise<ChatResponse> => {
    const { data } = await api.post<ChatResponse>('/chat', {
        message,
        thread_id: threadId,
    });
    return data;
};

export const confirmAction = async (
    threadId: string = 'default'
): Promise<ChatResponse> => {
    const { data } = await api.post<ChatResponse>(`/chat/confirm?thread_id=${threadId}`);
    return data;
};

export const cancelAction = async (
    threadId: string = 'default'
): Promise<ChatResponse> => {
    const { data } = await api.post<ChatResponse>(`/chat/cancel?thread_id=${threadId}`);
    return data;
};

export const clearHistory = async (
    threadId: string = 'default'
): Promise<void> => {
    await api.delete(`/chat/history?thread_id=${threadId}`);
};

export const getHistory = async (
    threadId: string
): Promise<any[]> => {
    const { data } = await api.get<{ history: any[] }>(`/chat/history/${threadId}`);
    return data.history;
};

// --- Tools ---
export const getTools = async (): Promise<string[]> => {
    const { data } = await api.get<{ tools: string[] }>('/tools');
    return data.tools;
};

// --- Connectors ---
export const getConnectors = async (): Promise<Connector[]> => {
    const { data } = await api.get<Connector[]>('/connectors');
    return data;
};

export const addConnector = async (
    connector: ConnectorCreate
): Promise<Connector> => {
    const { data } = await api.post<Connector>('/connectors', connector);
    return data;
};

export const removeConnector = async (id: string): Promise<void> => {
    await api.delete(`/connectors/${id}`);
};

export const getMCPCatalog = async (): Promise<ConnectorCatalog[]> => {
    const { data } = await api.get<ConnectorCatalog[]>('/connectors/catalog');
    return data;
};

// --- Health ---
export const getHealth = async (): Promise<{ status: string; agent_ready: boolean }> => {
    const { data } = await api.get('/health');
    return data;
};

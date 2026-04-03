export interface Message {
    id: string;
    role: 'user' | 'assistant';
    content: string;
    toolCalls?: string[];
    status?: 'SUCCESS' | 'INTERRUPT' | 'loading';
    timestamp: Date;
}

export interface Connector {
    id: string;
    name: string;
    command: string;
    args: string[];
    transport: string;
    status: 'connected' | 'pending' | 'error';
    tools: string[];
}

export interface ChatResponse {
    status: 'SUCCESS' | 'INTERRUPT';
    content: string;
    tool_calls: string[];
}

export interface ConnectorCreate {
    name: string;
    command: string;
    args: string[];
    transport: string;
}
export interface ChatRequest {
    message: string;
    thread_id?: string;
}

export interface ChatSession {
    id: string;
    title: string;
    lastMessage?: string;
    updatedAt: Date;
}

export interface ConnectorCatalog {
    id: string;
    name: string;
    command: string;
    args: string[];
    transport: string;
    description: string;
}

import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:8000',
});

export interface Paper {
    id: number;
    arxiv_id: string;
    title: string;
    authors: string;
    summary: string;
    url: string;
    source: string;
    published_date: string;
    is_relevant: boolean | null;
    relevance_score: number;
    relevance_reason: string | null;
    is_deep_researched: boolean;
    deep_research_content: string | null;
}

export interface Setting {
    key: string;
    value: string;
}

export const getPapers = async (relevantOnly = true) => {
    const response = await api.get<Paper[]>('/papers', {
        params: { relevant_only: relevantOnly }
    });
    return response.data;
};

export const getPaper = async (id: number) => {
    const response = await api.get<Paper>(`/papers/${id}`);
    return response.data;
};

export const triggerPipeline = async () => {
    await api.post('/trigger');
};

export const getSettings = async () => {
    const response = await api.get<Setting[]>('/settings');
    return response.data;
};

export const updateSetting = async (key: string, value: string) => {
    await api.post<Setting>('/settings', { key, value });
};

const API_BASE_URL = 'http://localhost:8000';

export const uploadPDF = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/upload-pdf`, {
        method: 'POST',
        body: formData,
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to upload PDF');
    }

    return response.json();
};

export const askQuestion = async (question) => {
    const response = await fetch(`${API_BASE_URL}/ask`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to get answer');
    }

    return response.json();
};

export const getDocuments = async () => {
    const response = await fetch(`${API_BASE_URL}/documents`);

    if (!response.ok) {
        throw new Error('Failed to fetch documents');
    }

    return response.json();
};

export const clearDocuments = async () => {
    const response = await fetch(`${API_BASE_URL}/documents`, {
        method: 'DELETE',
    });

    if (!response.ok) {
        throw new Error('Failed to clear documents');
    }

    return response.json();
};

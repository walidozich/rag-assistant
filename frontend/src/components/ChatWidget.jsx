import React, { useState, useRef, useEffect } from 'react';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import PDFUpload from './PDFUpload';
import DocumentList from './DocumentList';
import { askQuestion, getDocuments } from '../services/api';
import './ChatWidget.css';

const ChatWidget = () => {
    const [messages, setMessages] = useState([
        {
            id: 1,
            type: 'bot',
            text: 'Hello! I\'m your RAG assistant. Upload a PDF document and ask me questions about it.',
            timestamp: new Date(),
        }
    ]);
    const [isLoading, setIsLoading] = useState(false);
    const [documents, setDocuments] = useState([]);
    const [showUpload, setShowUpload] = useState(true);

    useEffect(() => {
        loadDocuments();
    }, []);

    const loadDocuments = async () => {
        try {
            const docs = await getDocuments();
            setDocuments(docs);
            if (docs.length > 0) {
                setShowUpload(false);
            }
        } catch (error) {
            console.error('Error loading documents:', error);
        }
    };

    const handleSendMessage = async (text) => {
        if (!text.trim()) return;

        // Add user message
        const userMessage = {
            id: Date.now(),
            type: 'user',
            text,
            timestamp: new Date(),
        };
        setMessages(prev => [...prev, userMessage]);

        // Show loading
        setIsLoading(true);

        try {
            // Get answer from backend
            const response = await askQuestion(text);

            // Add bot response
            const botMessage = {
                id: Date.now() + 1,
                type: 'bot',
                text: response.answer,
                sources: response.sources,
                timestamp: new Date(),
            };
            setMessages(prev => [...prev, botMessage]);
        } catch (error) {
            // Add error message
            const errorMessage = {
                id: Date.now() + 1,
                type: 'bot',
                text: `Sorry, I encountered an error: ${error.message}`,
                isError: true,
                timestamp: new Date(),
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleUploadSuccess = (docInfo) => {
        loadDocuments();

        const successMessage = {
            id: Date.now(),
            type: 'bot',
            text: `Successfully uploaded "${docInfo.filename}" (${docInfo.total_pages} pages, ${docInfo.chunks_count} chunks). You can now ask me questions about it!`,
            timestamp: new Date(),
        };
        setMessages(prev => [...prev, successMessage]);
    };

    return (
        <div className="chat-widget glass">
            <div className="chat-header">
                <div className="header-content">
                    <h2>RAG Chatbot</h2>
                    <p className="header-subtitle">Ask questions about your documents</p>
                </div>
                <button
                    className="toggle-upload-btn"
                    onClick={() => setShowUpload(!showUpload)}
                    title={showUpload ? 'Hide upload' : 'Show upload'}
                >
                    {showUpload ? '📄' : '📤'}
                </button>
            </div>

            {showUpload && (
                <div className="upload-section">
                    <PDFUpload onUploadSuccess={handleUploadSuccess} />
                    <DocumentList documents={documents} onUpdate={loadDocuments} />
                </div>
            )}

            <MessageList messages={messages} isLoading={isLoading} />

            <MessageInput onSend={handleSendMessage} disabled={isLoading} />
        </div>
    );
};

export default ChatWidget;

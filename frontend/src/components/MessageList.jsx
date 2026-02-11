import React, { useRef, useEffect } from 'react';
import './MessageList.css';

const MessageList = ({ messages, isLoading }) => {
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isLoading]);

    return (
        <div className="message-list">
            {messages.map((message) => (
                <div
                    key={message.id}
                    className={`message ${message.type} ${message.isError ? 'error' : ''}`}
                >
                    <div className="message-content">
                        <p className="message-text">{message.text}</p>

                        {message.sources && message.sources.length > 0 && (
                            <div className="message-sources">
                                <p className="sources-title">📚 Sources:</p>
                                {message.sources.map((source, idx) => (
                                    <div key={idx} className="source-item">
                                        <span className="source-label">
                                            {source.filename} - Page {source.page}
                                        </span>
                                        {source.text_preview && (
                                            <p className="source-preview">{source.text_preview}</p>
                                        )}
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                    <span className="message-time">
                        {message.timestamp.toLocaleTimeString([], {
                            hour: '2-digit',
                            minute: '2-digit'
                        })}
                    </span>
                </div>
            ))}

            {isLoading && (
                <div className="message bot typing">
                    <div className="typing-indicator">
                        <span></span>
                        <span></span>
                        <span></span>
                    </div>
                </div>
            )}

            <div ref={messagesEndRef} />
        </div>
    );
};

export default MessageList;

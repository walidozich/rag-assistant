import React from 'react';
import { clearDocuments } from '../services/api';
import './DocumentList.css';

const DocumentList = ({ documents, onUpdate }) => {
    const handleClear = async () => {
        if (window.confirm('Are you sure you want to clear all documents?')) {
            try {
                await clearDocuments();
                onUpdate();
            } catch (error) {
                console.error('Error clearing documents:', error);
            }
        }
    };

    if (documents.length === 0) {
        return null;
    }

    return (
        <div className="document-list">
            <div className="list-header">
                <h3>Uploaded Documents ({documents.length})</h3>
                <button onClick={handleClear} className="clear-btn">
                    Clear All
                </button>
            </div>
            <div className="documents">
                {documents.map((doc, idx) => (
                    <div key={idx} className="document-item">
                        <div className="doc-icon">📄</div>
                        <div className="doc-info">
                            <p className="doc-name">{doc.filename}</p>
                            <p className="doc-meta">
                                {doc.total_pages} pages • {doc.chunks_count} chunks
                            </p>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default DocumentList;

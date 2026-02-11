import React, { useState } from 'react';
import { uploadPDF } from '../services/api';
import './PDFUpload.css';

const PDFUpload = ({ onUploadSuccess }) => {
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState(null);
    const [dragActive, setDragActive] = useState(false);

    const handleFile = async (file) => {
        if (!file) return;

        if (!file.name.endsWith('.pdf')) {
            setError('Please upload a PDF file');
            return;
        }

        setUploading(true);
        setError(null);

        try {
            const result = await uploadPDF(file);
            onUploadSuccess(result.document);
        } catch (err) {
            setError(err.message);
        } finally {
            setUploading(false);
        }
    };

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setDragActive(true);
        } else if (e.type === 'dragleave') {
            setDragActive(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            handleFile(e.dataTransfer.files[0]);
        }
    };

    const handleChange = (e) => {
        if (e.target.files && e.target.files[0]) {
            handleFile(e.target.files[0]);
        }
    };

    return (
        <div className="pdf-upload">
            <div
                className={`upload-area ${dragActive ? 'drag-active' : ''} ${uploading ? 'uploading' : ''}`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
            >
                <input
                    type="file"
                    id="pdf-input"
                    accept=".pdf"
                    onChange={handleChange}
                    disabled={uploading}
                    className="file-input"
                />
                <label htmlFor="pdf-input" className="upload-label">
                    {uploading ? (
                        <>
                            <div className="spinner"></div>
                            <p>Uploading and processing...</p>
                        </>
                    ) : (
                        <>
                            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12" />
                            </svg>
                            <p className="upload-text">
                                <strong>Click to upload</strong> or drag and drop
                            </p>
                            <p className="upload-hint">PDF files only</p>
                        </>
                    )}
                </label>
            </div>
            {error && <p className="error-message">{error}</p>}
        </div>
    );
};

export default PDFUpload;

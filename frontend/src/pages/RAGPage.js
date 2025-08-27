import React, { useState, useRef, useEffect } from 'react';
import { 
  DocumentArrowUpIcon, 
  MagnifyingGlassIcon, 
  ChatBubbleLeftRightIcon,
  DocumentTextIcon,
  Cog6ToothIcon,
  TrashIcon,
  PlayIcon,
  StopIcon
} from '@heroicons/react/24/outline';
import axios from 'axios';

const RAGPage = () => {
  const [documents, setDocuments] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [ragMessages, setRagMessages] = useState([]);
  const [ragInput, setRagInput] = useState('');
  const [isRagLoading, setIsRagLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('documents');

  // Load documents on component mount
  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/documents/documents/');
      // Handle paginated response - documents are in response.data.results
      const documentsData = response.data.results || [];
      setDocuments(documentsData);
    } catch (error) {
      console.error('Error loading documents:', error);
      setDocuments([]); // Set empty array on error
    }
  };

  const handleFileUpload = async (event) => {
    console.log('File upload triggered:', event.target.files);
    const files = Array.from(event.target.files);
    console.log('Files to upload:', files);
    setIsUploading(true);

    try {
      for (const file of files) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('title', file.name);
        formData.append('description', `Uploaded ${file.name}`);
        
        // Determine document type from file extension
        const fileExtension = file.name.split('.').pop().toLowerCase();
        let documentType = 'txt'; // default
        if (fileExtension === 'pdf') documentType = 'pdf';
        else if (fileExtension === 'docx') documentType = 'docx';
        else if (fileExtension === 'md') documentType = 'md';
        else if (fileExtension === 'html') documentType = 'html';
        
        formData.append('document_type', documentType);
        formData.append('file_size', file.size);

        console.log('Uploading file:', file.name, 'with type:', documentType, 'size:', file.size);
        console.log('FormData contents:');
        for (let [key, value] of formData.entries()) {
          console.log(key, value);
        }

        await axios.post('http://localhost:8000/api/documents/upload/', formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        });
      }
      
      // Reload documents after upload
      await loadDocuments();
    } catch (error) {
      console.error('Error uploading file:', error);
      if (error.response?.data) {
        alert(`Error uploading file: ${JSON.stringify(error.response.data)}`);
      } else {
        alert('Error uploading file. Please try again.');
      }
    } finally {
      setIsUploading(false);
    }
  };

  const processDocument = async (documentId) => {
    setIsProcessing(true);
    try {
      await axios.get(`http://localhost:8000/api/documents/process/${documentId}/`);
      await loadDocuments(); // Reload to get updated status
    } catch (error) {
      console.error('Error processing document:', error);
      alert('Error processing document. Please try again.');
    } finally {
      setIsProcessing(false);
    }
  };

  const deleteDocument = async (documentId) => {
    if (window.confirm('Are you sure you want to delete this document?')) {
      try {
        await axios.delete(`http://localhost:8000/api/documents/documents/${documentId}/`);
        await loadDocuments();
      } catch (error) {
        console.error('Error deleting document:', error);
        alert('Error deleting document. Please try again.');
      }
    }
  };

  const performSearch = async () => {
    if (!searchQuery.trim()) return;

    setIsSearching(true);
    try {
      const response = await axios.post('http://localhost:8000/api/rag/search/', {
        query: searchQuery,
        limit: 5
      });
      setSearchResults(response.data.results || []);
    } catch (error) {
      console.error('Error performing search:', error);
      setSearchResults([]);
    } finally {
      setIsSearching(false);
    }
  };

  const sendRagMessage = async () => {
    if (!ragInput.trim() || isRagLoading) return;

    const userMessage = {
      id: Date.now(),
      content: ragInput,
      role: 'user',
      timestamp: new Date().toISOString()
    };

    setRagMessages(prev => [...prev, userMessage]);
    setRagInput('');
    setIsRagLoading(true);

    try {
      const response = await axios.post('http://localhost:8000/api/rag/chat/', {
        message: ragInput,
        use_rag: true
      });

      const assistantMessage = {
        id: Date.now() + 1,
        content: response.data.response || response.data.message,
        role: 'assistant',
        timestamp: new Date().toISOString()
      };

      setRagMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending RAG message:', error);
      const errorMessage = {
        id: Date.now() + 1,
        content: 'Sorry, there was an error processing your message. Please try again.',
        role: 'assistant',
        timestamp: new Date().toISOString(),
        isError: true
      };
      setRagMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsRagLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (activeTab === 'search') {
        performSearch();
      } else if (activeTab === 'chat') {
        sendRagMessage();
      }
    }
  };

  const clearRagChat = () => {
    setRagMessages([]);
  };

  return (
    <div className="flex flex-col h-full max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200 bg-white">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">RAG System</h1>
          <p className="text-sm text-gray-600">Retrieval-Augmented Generation with Document Processing</p>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-gray-200 bg-white">
        <button
          onClick={() => setActiveTab('documents')}
          className={`px-4 py-2 text-sm font-medium border-b-2 ${
            activeTab === 'documents'
              ? 'border-blue-500 text-blue-600'
              : 'border-transparent text-gray-500 hover:text-gray-700'
          }`}
        >
          <DocumentTextIcon className="inline h-4 w-4 mr-2" />
          Documents
        </button>
        <button
          onClick={() => setActiveTab('search')}
          className={`px-4 py-2 text-sm font-medium border-b-2 ${
            activeTab === 'search'
              ? 'border-blue-500 text-blue-600'
              : 'border-transparent text-gray-500 hover:text-gray-700'
          }`}
        >
          <MagnifyingGlassIcon className="inline h-4 w-4 mr-2" />
          Search
        </button>
        <button
          onClick={() => setActiveTab('chat')}
          className={`px-4 py-2 text-sm font-medium border-b-2 ${
            activeTab === 'chat'
              ? 'border-blue-500 text-blue-600'
              : 'border-transparent text-gray-500 hover:text-gray-700'
          }`}
        >
          <ChatBubbleLeftRightIcon className="inline h-4 w-4 mr-2" />
          RAG Chat
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4">
        {activeTab === 'documents' && (
          <div className="space-y-6">
            {/* Upload Section */}
            <div className="bg-white p-6 rounded-lg border border-gray-200">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Upload Documents</h2>
              <div className="flex items-center space-x-4">
                <input
                  type="file"
                  onChange={handleFileUpload}
                  multiple
                  accept=".pdf,.docx,.txt"
                  className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-medium file:bg-blue-600 file:text-white hover:file:bg-blue-700"
                  disabled={isUploading}
                />
                <span className="text-sm text-gray-600">
                  Supported: PDF, DOCX, TXT
                </span>
              </div>
            </div>

            {/* Documents List */}
            <div className="bg-white rounded-lg border border-gray-200">
              <div className="px-6 py-4 border-b border-gray-200">
                <h2 className="text-lg font-semibold text-gray-900">Documents</h2>
              </div>
              <div className="divide-y divide-gray-200">
                {(!Array.isArray(documents) || documents.length === 0) ? (
                  <div className="px-6 py-8 text-center">
                    <DocumentTextIcon className="mx-auto h-12 w-12 text-gray-400" />
                    <h3 className="mt-2 text-sm font-medium text-gray-900">No documents</h3>
                    <p className="mt-1 text-sm text-gray-500">Upload documents to get started with RAG.</p>
                  </div>
                ) : (
                  (Array.isArray(documents) ? documents : []).map((doc) => (
                    <div key={doc.id} className="px-6 py-4 flex items-center justify-between">
                      <div className="flex-1">
                        <h3 className="text-sm font-medium text-gray-900">{doc.title}</h3>
                        <p className="text-sm text-gray-500">{doc.description}</p>
                        <div className="flex items-center mt-1 space-x-4 text-xs text-gray-500">
                          <span>Status: {doc.status}</span>
                          <span>Size: {doc.file_size} bytes</span>
                          <span>Uploaded: {new Date(doc.created_at).toLocaleDateString()}</span>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        {doc.status === 'uploaded' && (
                          <button
                            onClick={() => processDocument(doc.id)}
                            disabled={isProcessing}
                            className="flex items-center px-3 py-1 text-sm bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
                          >
                            <PlayIcon className="h-4 w-4 mr-1" />
                            Process
                          </button>
                        )}
                        {doc.status === 'processing' && (
                          <div className="flex items-center px-3 py-1 text-sm bg-yellow-100 text-yellow-800 rounded">
                            <Cog6ToothIcon className="h-4 w-4 mr-1 animate-spin" />
                            Processing
                          </div>
                        )}
                        <button
                          onClick={() => deleteDocument(doc.id)}
                          className="flex items-center px-3 py-1 text-sm bg-red-600 text-white rounded hover:bg-red-700"
                        >
                          <TrashIcon className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'search' && (
          <div className="space-y-6">
            {/* Search Input */}
            <div className="bg-white p-6 rounded-lg border border-gray-200">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Semantic Search</h2>
              <div className="flex space-x-4">
                <div className="flex-1">
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Enter your search query..."
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  />
                </div>
                <button
                  onClick={performSearch}
                  disabled={!searchQuery.trim() || isSearching}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50"
                >
                  {isSearching ? (
                    <div className="flex items-center">
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Searching...
                    </div>
                  ) : (
                    <div className="flex items-center">
                      <MagnifyingGlassIcon className="h-5 w-5 mr-2" />
                      Search
                    </div>
                  )}
                </button>
              </div>
            </div>

            {/* Search Results */}
            {searchResults.length > 0 && (
              <div className="bg-white rounded-lg border border-gray-200">
                <div className="px-6 py-4 border-b border-gray-200">
                  <h3 className="text-lg font-semibold text-gray-900">Search Results</h3>
                </div>
                <div className="divide-y divide-gray-200">
                  {searchResults.map((result, index) => (
                    <div key={index} className="px-6 py-4">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <h4 className="text-sm font-medium text-gray-900">
                            Document: {result.document_title || 'Unknown'}
                          </h4>
                          <p className="mt-1 text-sm text-gray-600">{result.content}</p>
                          <div className="mt-2 flex items-center space-x-4 text-xs text-gray-500">
                            <span>Score: {result.score?.toFixed(3) || 'N/A'}</span>
                            <span>Chunk: {result.chunk_id || 'N/A'}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'chat' && (
          <div className="flex flex-col h-full">
            {/* Chat Header */}
            <div className="flex items-center justify-between p-4 border-b border-gray-200 bg-white">
              <div>
                <h2 className="text-lg font-semibold text-gray-900">RAG Chat</h2>
                <p className="text-sm text-gray-600">Chat with AI using your uploaded documents</p>
              </div>
              <button
                onClick={clearRagChat}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 border border-gray-300 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                Clear Chat
              </button>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {ragMessages.length === 0 ? (
                <div className="text-center py-12">
                  <ChatBubbleLeftRightIcon className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No messages yet</h3>
                  <p className="mt-1 text-sm text-gray-500">Start a conversation with RAG-powered AI.</p>
                </div>
              ) : (
                ragMessages.map((message) => (
                  <div
                    key={message.id}
                    className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                        message.role === 'user'
                          ? 'bg-blue-600 text-white'
                          : message.isError
                          ? 'bg-red-100 text-red-800'
                          : 'bg-gray-100 text-gray-900'
                      }`}
                    >
                      <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                      <p className="text-xs opacity-70 mt-1">
                        {new Date(message.timestamp).toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                ))
              )}
              
              {isRagLoading && (
                <div className="flex justify-start">
                  <div className="bg-gray-100 text-gray-900 max-w-xs lg:max-w-md px-4 py-2 rounded-lg">
                    <div className="flex items-center space-x-2">
                      <div className="flex space-x-1">
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      </div>
                      <span className="text-sm">AI is thinking...</span>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Input */}
            <div className="border-t border-gray-200 bg-white p-4">
              <div className="flex space-x-4">
                <div className="flex-1">
                  <textarea
                    value={ragInput}
                    onChange={(e) => setRagInput(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Ask questions about your documents..."
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none"
                    rows="3"
                    disabled={isRagLoading}
                  />
                </div>
                <div className="flex flex-col space-y-2">
                  <button
                    onClick={sendRagMessage}
                    disabled={!ragInput.trim() || isRagLoading}
                    className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isRagLoading ? (
                      <StopIcon className="h-5 w-5" />
                    ) : (
                      <ChatBubbleLeftRightIcon className="h-5 w-5" />
                    )}
                  </button>
                </div>
              </div>
              <div className="mt-2 text-xs text-gray-500">
                Press Enter to send, Shift+Enter for new line
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default RAGPage; 
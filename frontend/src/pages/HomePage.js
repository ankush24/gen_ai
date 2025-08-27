import React from 'react';
import { Link } from 'react-router-dom';
import { 
  ChatBubbleLeftRightIcon, 
  DocumentTextIcon, 
  MagnifyingGlassIcon,
  WrenchScrewdriverIcon,
  AcademicCapIcon,
  BookOpenIcon,
  CodeBracketIcon,
  RocketLaunchIcon,
  Cog6ToothIcon
} from '@heroicons/react/24/outline';

const HomePage = () => {
  const features = [
    {
      name: 'OpenAI Chat',
      description: 'Interactive chat with GPT models including streaming responses and conversation management.',
      icon: ChatBubbleLeftRightIcon,
      href: '/chat',
      color: 'bg-blue-500',
    },
    {
      name: 'Document Management',
      description: 'Upload, process, and manage documents with automatic text extraction and chunking.',
      icon: DocumentTextIcon,
      href: '/documents',
      color: 'bg-green-500',
    },
    {
      name: 'RAG System',
      description: 'Retrieval-Augmented Generation with vector embeddings and semantic search.',
      icon: MagnifyingGlassIcon,
      href: '/rag',
      color: 'bg-purple-500',
    },
    {
      name: 'MCP Tools',
      description: 'Model Context Protocol implementation with function calling and tool execution.',
      icon: WrenchScrewdriverIcon,
      href: '/mcp',
      color: 'bg-orange-500',
    },
  ];

  const learningTopics = [
    {
      title: 'Generative AI Fundamentals',
      description: 'Understanding OpenAI API, models, and prompt engineering',
      topics: ['OpenAI API Integration', 'Model Selection', 'Prompt Engineering', 'Temperature & Parameters'],
    },
    {
      title: 'RAG Implementation',
      description: 'Building retrieval-augmented generation systems',
      topics: ['Document Processing', 'Vector Embeddings', 'Similarity Search', 'Context Assembly'],
    },
    {
      title: 'Advanced Concepts',
      description: 'Advanced topics in AI application development',
      topics: ['MCP Protocol', 'Function Calling', 'Tool Integration', 'Streaming Responses'],
    },
  ];

  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="text-center">
        <h1 className="text-4xl font-bold tracking-tight text-gray-900 sm:text-6xl">
          <span className="gradient-text">Generative AI</span> & RAG Demo
        </h1>
        <p className="mt-6 text-lg leading-8 text-gray-600 max-w-3xl mx-auto">
          A comprehensive demonstration of Generative AI, Retrieval-Augmented Generation (RAG), 
          and Model Context Protocol (MCP) using OpenAI, Django, and React.
        </p>
        <div className="mt-10 flex items-center justify-center gap-x-6">
          <Link
            to="/chat"
            className="btn btn-primary"
          >
            <RocketLaunchIcon className="h-5 w-5 mr-2" />
            Get Started
          </Link>
          <Link
            to="/settings"
            className="btn btn-outline"
          >
            <Cog6ToothIcon className="h-5 w-5 mr-2" />
            Configure
          </Link>
        </div>
      </div>

      {/* Features Grid */}
      <div className="mt-16">
        <h2 className="text-2xl font-bold text-gray-900 mb-8">Core Features</h2>
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {features.map((feature) => (
            <Link
              key={feature.name}
              to={feature.href}
              className="card hover:shadow-md transition-shadow duration-200"
            >
              <div className="card-body text-center">
                <div className={`inline-flex p-3 rounded-lg ${feature.color} text-white mb-4`}>
                  <feature.icon className="h-6 w-6" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">{feature.name}</h3>
                <p className="text-sm text-gray-600">{feature.description}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* Learning Topics */}
      <div className="mt-16">
        <h2 className="text-2xl font-bold text-gray-900 mb-8">Learning Topics</h2>
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-3">
          {learningTopics.map((topic, index) => (
            <div key={index} className="card">
              <div className="card-header">
                <div className="flex items-center">
                  <AcademicCapIcon className="h-6 w-6 text-primary-600 mr-3" />
                  <h3 className="text-lg font-semibold text-gray-900">{topic.title}</h3>
                </div>
              </div>
              <div className="card-body">
                <p className="text-gray-600 mb-4">{topic.description}</p>
                <ul className="space-y-2">
                  {topic.topics.map((item, itemIndex) => (
                    <li key={itemIndex} className="flex items-center text-sm text-gray-700">
                      <div className="w-2 h-2 bg-primary-500 rounded-full mr-3"></div>
                      {item}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Start Guide */}
      <div className="mt-16">
        <div className="card">
          <div className="card-header">
            <div className="flex items-center">
              <BookOpenIcon className="h-6 w-6 text-primary-600 mr-3" />
              <h3 className="text-lg font-semibold text-gray-900">Quick Start Guide</h3>
            </div>
          </div>
          <div className="card-body">
            <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
              <div>
                <h4 className="font-medium text-gray-900 mb-3">Backend Setup</h4>
                <ol className="space-y-2 text-sm text-gray-600">
                  <li>1. Install Python dependencies: <code className="bg-gray-100 px-2 py-1 rounded">pip install -r requirements.txt</code></li>
                  <li>2. Set up environment variables (OPENAI_API_KEY)</li>
                  <li>3. Run migrations: <code className="bg-gray-100 px-2 py-1 rounded">python manage.py migrate</code></li>
                  <li>4. Start Django server: <code className="bg-gray-100 px-2 py-1 rounded">python manage.py runserver</code></li>
                </ol>
              </div>
              <div>
                <h4 className="font-medium text-gray-900 mb-3">Frontend Setup</h4>
                <ol className="space-y-2 text-sm text-gray-600">
                  <li>1. Install Node.js dependencies: <code className="bg-gray-100 px-2 py-1 rounded">npm install</code></li>
                  <li>2. Start development server: <code className="bg-gray-100 px-2 py-1 rounded">npm start</code></li>
                  <li>3. Open browser to <code className="bg-gray-100 px-2 py-1 rounded">http://localhost:3000</code></li>
                </ol>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Technology Stack */}
      <div className="mt-16">
        <h2 className="text-2xl font-bold text-gray-900 mb-8">Technology Stack</h2>
        <div className="grid grid-cols-2 gap-6 sm:grid-cols-4 lg:grid-cols-6">
          {[
            { name: 'Django', color: 'bg-green-600' },
            { name: 'React', color: 'bg-blue-600' },
            { name: 'OpenAI', color: 'bg-purple-600' },
            { name: 'ChromaDB', color: 'bg-orange-600' },
            { name: 'LangChain', color: 'bg-red-600' },
            { name: 'Tailwind', color: 'bg-cyan-600' },
          ].map((tech) => (
            <div key={tech.name} className="text-center">
              <div className={`inline-flex items-center justify-center w-16 h-16 rounded-lg ${tech.color} text-white text-lg font-semibold mb-2`}>
                <CodeBracketIcon className="h-8 w-8" />
              </div>
              <p className="text-sm font-medium text-gray-900">{tech.name}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default HomePage; 
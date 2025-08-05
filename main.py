"""
Refactored Main Application with Strands Agent Swarm and Ollama Integration
"""

import asyncio
import logging
import os
import sqlite3
from typing import List
from datetime import datetime
import json

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
import uvicorn
import aiofiles

from graph_orchestrator import HybridOrchestrator, OptimizedGraphOrchestrator
from optimized_orchestrator import OptimizedOrchestrator
from background_processor import get_background_processor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Initialize FastAPI app
app = FastAPI(
    title="OCR Receipt Processing Agent Swarm with Graph Multi-Agent Pattern",
    description="A sophisticated multi-agent system for processing PDF receipts using OCR, powered by Graph Multi-Agent Pattern and Ollama",
    version="3.0.0"
)

# Load configuration from config.env if it exists
config_path = 'config.env'
if os.path.exists(config_path):
    with open(config_path, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

# Initialize orchestrator with configurable options
USE_GRAPH = os.getenv('USE_GRAPH', 'true').lower() == 'true'
USE_OLLAMA = os.getenv('USE_OLLAMA', 'true').lower() == 'true'
USE_STRANDS = os.getenv('USE_STRANDS', 'true').lower() == 'true'
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2')
USE_ENHANCEMENT = os.getenv('USE_ENHANCEMENT', 'true').lower() == 'true'

# Choose between optimized and hybrid orchestrator
if USE_STRANDS:
    try:
        # Use the new optimized orchestrator with caching and background processing
        orchestrator = OptimizedOrchestrator(
            use_enhancement=USE_ENHANCEMENT,
            use_ollama=USE_OLLAMA,
            use_strands=USE_STRANDS,
            ollama_model=OLLAMA_MODEL
        )
        print("✅ Using OptimizedOrchestrator with caching and background processing")
    except Exception as e:
        print(f"⚠️ Failed to initialize OptimizedOrchestrator: {str(e)}")
        orchestrator = OptimizedGraphOrchestrator(
            use_enhancement=USE_ENHANCEMENT,
            use_ollama=USE_OLLAMA,
            use_strands=USE_STRANDS,
            ollama_model=OLLAMA_MODEL
        )
        print("✅ Using OptimizedGraphOrchestrator as fallback")
else:
    orchestrator = HybridOrchestrator(
        use_graph=USE_GRAPH,
        use_enhancement=USE_ENHANCEMENT,
        use_ollama=USE_OLLAMA,
        ollama_model=OLLAMA_MODEL
    )
    print("✅ Using HybridOrchestrator")

# Database configuration
DATABASE_PATH = os.getenv('DATABASE_PATH', 'receipts.db')
UPLOADS_DIR = os.getenv('UPLOADS_DIR', 'uploads')

# Ensure uploads directory exists
os.makedirs(UPLOADS_DIR, exist_ok=True)


def init_database():
    """Initialize SQLite database for storing receipt data."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            processing_status TEXT DEFAULT 'pending',
            processing_result TEXT,
            strand_id TEXT,
            processing_time REAL,
            ollama_enhanced BOOLEAN DEFAULT FALSE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS processing_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_files INTEGER DEFAULT 0,
            processed_files INTEGER DEFAULT 0,
            failed_files INTEGER DEFAULT 0
        )
    ''')

    conn.commit()
    conn.close()


def save_receipt_result(filename: str, processing_status: str, processing_result: dict = None, 
                       processing_time: float = None, ollama_enhanced: bool = False):
    """Save receipt processing result to database."""
    print(f"DEBUG: Attempting to save receipt result for {filename} with status {processing_status}")
    
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Check if record already exists
        cursor.execute('SELECT id FROM receipts WHERE filename = ?', (filename,))
        existing = cursor.fetchone()
        
        # Prepare processing result for JSON serialization
        serializable_result = None
        if processing_result:
            try:
                # Create a clean copy of the result that can be serialized
                clean_result = {}
                for key, value in processing_result.items():
                    if isinstance(value, (str, int, float, bool, type(None))):
                        clean_result[key] = value
                    elif isinstance(value, (list, tuple)):
                        # Handle lists/tuples by converting non-serializable items to strings
                        clean_list = []
                        for item in value:
                            if isinstance(item, (str, int, float, bool, type(None))):
                                clean_list.append(item)
                            else:
                                clean_list.append(str(item))
                        clean_result[key] = clean_list
                    elif isinstance(value, dict):
                        # Handle nested dictionaries
                        clean_dict = {}
                        for k, v in value.items():
                            if isinstance(v, (str, int, float, bool, type(None))):
                                clean_dict[k] = v
                            else:
                                clean_dict[k] = str(v)
                        clean_result[key] = clean_dict
                    else:
                        # Convert any other objects to strings
                        clean_result[key] = str(value)
                
                serializable_result = json.dumps(clean_result)
            except Exception as json_error:
                print(f"DEBUG: JSON serialization failed for {filename}: {str(json_error)}")
                # Create a minimal result with just the status
                minimal_result = {
                    'status': processing_result.get('status', 'unknown'),
                    'error': f'JSON serialization failed: {str(json_error)}',
                    'timestamp': datetime.now().isoformat()
                }
                serializable_result = json.dumps(minimal_result)
        
        if existing:
            # Update existing record
            cursor.execute('''
                UPDATE receipts 
                SET processing_status = ?, processing_result = ?, processing_time = ?, ollama_enhanced = ?
                WHERE filename = ?
            ''', (
                processing_status,
                serializable_result,
                processing_time,
                ollama_enhanced,
                filename
            ))
        else:
            # Insert new record
            cursor.execute('''
                INSERT INTO receipts (filename, processing_status, processing_result, processing_time, ollama_enhanced)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                filename,
                processing_status,
                serializable_result,
                processing_time,
                ollama_enhanced
            ))
        
        conn.commit()
        print(f"DEBUG: Successfully saved receipt result for {filename}: {processing_status}")
        logging.info(f"Saved receipt result for {filename}: {processing_status}")
        
    except Exception as e:
        print(f"DEBUG: Failed to save receipt result for {filename}: {str(e)}")
        logging.error(f"Failed to save receipt result: {str(e)}")
        # Don't let database errors stop the processing
    finally:
        if 'conn' in locals():
            conn.close()


@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    init_database()
    
    # Initialize background processor
    background_processor = get_background_processor()
    logging.info("Background processor initialized")
    
    # Log system status
    status = await orchestrator.get_system_status()
    logging.info(f"System initialized with status: {status}")


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Main dashboard for the application."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>OCR Receipt Processing Agent Swarm</title>
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0; padding: 20px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container { 
                max-width: 1400px; margin: 0 auto; 
                background: rgba(255, 255, 255, 0.95); 
                border-radius: 15px; 
                padding: 30px; 
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            }
            h1 { 
                color: #2c3e50; text-align: center; margin-bottom: 30px; 
                font-size: 2.5em; font-weight: 300;
                text-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            h2 { 
                color: #34495e; margin-bottom: 15px; 
                font-weight: 500; font-size: 1.4em;
            }
            .upload-section, .status-section, .results-section { 
                background: white; 
                padding: 25px; 
                margin-bottom: 25px; 
                border-radius: 12px; 
                box-shadow: 0 8px 25px rgba(0,0,0,0.08);
                border: 1px solid rgba(0,0,0,0.05);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }
            .upload-section:hover, .status-section:hover, .results-section:hover {
                transform: translateY(-2px);
                box-shadow: 0 12px 35px rgba(0,0,0,0.12);
            }
            input[type="file"] { 
                margin-bottom: 15px; 
                padding: 10px;
                border: 2px dashed #007bff;
                border-radius: 8px;
                background: #f8f9fa;
                width: 100%;
                box-sizing: border-box;
            }
            button { 
                background: linear-gradient(135deg, #007bff 0%, #0056b3 100%); 
                color: white; 
                border: none; 
                padding: 12px 24px; 
                border-radius: 8px; 
                cursor: pointer; 
                font-weight: 500;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(0,123,255,0.3);
            }
            button:hover { 
                background: linear-gradient(135deg, #0056b3 0%, #004085 100%);
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(0,123,255,0.4);
            }
            .progress { 
                background: #e9ecef; 
                border-radius: 15px; 
                height: 25px; 
                margin: 15px 0; 
                overflow: hidden; 
                box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);
            }
            .progress-bar { 
                background: linear-gradient(90deg, #007bff 0%, #0056b3 100%); 
                height: 100%; 
                width: 0%; 
                transition: width 0.5s ease; 
                border-radius: 15px;
            }
            input[type="text"] { 
                padding: 12px; 
                border: 2px solid #e9ecef; 
                border-radius: 8px; 
                margin-right: 10px; 
                font-size: 14px;
                transition: border-color 0.3s ease;
                box-sizing: border-box;
            }
            input[type="text"]:focus {
                outline: none;
                border-color: #007bff;
                box-shadow: 0 0 0 3px rgba(0,123,255,0.1);
            }
            .status-indicator {
                display: inline-block;
                width: 12px;
                height: 12px;
                border-radius: 50%;
                margin-right: 8px;
                animation: pulse 2s infinite;
            }
            .status-online { background: #28a745; }
            .status-offline { background: #dc3545; }
            @keyframes pulse {
                0% { opacity: 1; }
                50% { opacity: 0.5; }
                100% { opacity: 1; }
            }
            .grid-container {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-top: 20px;
            }
            .card {
                background: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.08);
                border: 1px solid rgba(0,0,0,0.05);
                transition: transform 0.2s ease;
            }
            .card:hover {
                transform: translateY(-3px);
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>OCR Receipt Processing Agent Swarm</h1>
            
            <div class="upload-section">
                <h2>Upload PDF Receipts</h2>
                <form id="uploadForm">
                    <input type="file" id="files" name="files" multiple accept=".pdf" required>
                    <button type="submit">Process Receipts</button>
                </form>
            </div>
            
            <div class="status-section">
                <h2>System Status</h2>
                <div id="systemStatus">Loading...</div>
            </div>
            
            <div class="status-section" style="background: #e8f5e8; border-left: 4px solid #4CAF50;">
                <h2>🌍 Language Capabilities</h2>
                <div id="languageStatus">Loading language capabilities...</div>
            </div>
            
            <div class="status-section">
                <h2>Background Processing Status</h2>
                <div id="processingStatus">No active processing</div>
                <div class="progress">
                    <div class="progress-bar" id="progressBar"></div>
                </div>
                <button onclick="refreshJobs()">Refresh Jobs</button>
                <div id="jobsList">Loading jobs...</div>
            </div>
            
            <div class="results-section">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <h2 style="margin: 0;">📄 Recent Results</h2>
                    <button onclick="fetchRecentResults()" style="background: #007bff; color: white; border: none; 
                               padding: 8px 15px; border-radius: 5px; cursor: pointer; font-size: 14px;">
                        🔄 Refresh
                    </button>
                </div>
                <div id="recentResults">Loading...</div>
            </div>
            
            <div class="results-section">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <h2 style="margin: 0;">📊 Available Reports</h2>
                    <button onclick="fetchReports()" style="background: #007bff; color: white; border: none; 
                               padding: 8px 15px; border-radius: 5px; cursor: pointer; font-size: 14px;">
                        🔄 Refresh
                    </button>
                </div>
                <div id="reportsList">Loading...</div>
            </div>
            
            <div class="results-section" style="background: #f8f9fa; border-left: 4px solid #6c757d;">
                <h2>🔍 Manual Lookup Tools</h2>
                <p style="color: #666; margin-bottom: 15px;">Use these tools to manually look up specific receipts or reports by filename.</p>
                
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                    <div>
                        <h3 style="margin-top: 0; color: #495057;">📄 Receipt Details</h3>
                        <div style="display: flex; gap: 10px; margin-bottom: 10px;">
                            <input type="text" id="receiptFilename" placeholder="Enter receipt filename (e.g., german3.pdf)" 
                                   style="flex: 1; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
                            <button onclick="getReceiptDetails()" style="background: #28a745; color: white; border: none; 
                                       padding: 8px 15px; border-radius: 4px; cursor: pointer;">🔍 Lookup</button>
                        </div>
                        <div id="receiptDetails" style="min-height: 50px; padding: 10px; background: white; border-radius: 4px; border: 1px solid #ddd;">
                            Enter a filename above to view details
                        </div>
                    </div>
                    
                    <div>
                        <h3 style="margin-top: 0; color: #495057;">📊 Report Details</h3>
                        <div style="display: flex; gap: 10px; margin-bottom: 10px;">
                            <input type="text" id="reportFilename" placeholder="Enter report filename (e.g., visualizations_20250805_112101.json)" 
                                   style="flex: 1; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
                            <button onclick="getReportDetails()" style="background: #17a2b8; color: white; border: none; 
                                       padding: 8px 15px; border-radius: 4px; cursor: pointer;">🔍 Lookup</button>
                        </div>
                        <div id="reportDetails" style="min-height: 50px; padding: 10px; background: white; border-radius: 4px; border: 1px solid #ddd;">
                            Enter a filename above to view details
                        </div>
                    </div>
                </div>
                
                <div style="margin-top: 20px;">
                    <h3 style="margin-top: 0; color: #495057;">🖼️ Display Receipt</h3>
                    <div style="display: flex; gap: 10px; margin-bottom: 10px;">
                        <input type="text" id="displayFilename" placeholder="Enter receipt filename (e.g., german3.pdf)" 
                               style="flex: 1; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
                        <button onclick="getDisplayResult()" style="background: #fd7e14; color: white; border: none; 
                                   padding: 8px 15px; border-radius: 4px; cursor: pointer;">🖼️ Display</button>
                    </div>
                    <div id="displayResult" style="min-height: 50px; padding: 10px; background: white; border-radius: 4px; border: 1px solid #ddd;">
                        Enter a filename above to view formatted receipt
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            // Fetch system status
            async function fetchStatus() {
                try {
                    console.log('Fetching system status...');
                    const response = await fetch('/status');
                    console.log('Status response status:', response.status);
                    
                    if (!response.ok) {
                        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                    }
                    
                    const status = await response.json();
                    console.log('System status:', status);
                    
                    // Handle both old and new status formats
                    const processingMode = status.processing_mode || status.orchestrator_type || 'Graph Multi-Agent';
                    const mcpEnabled = status.mcp_enabled || status.use_graph || false;
                    const ollamaEnabled = status.ollama_enabled || status.use_ollama || false;
                    const mcpServer = status.mcp_server_url || 'Graph Orchestrator';
                    
                    // Check for language detection and translation capabilities
                    const graphStatus = status.graph_status || {};
                    const agents = graphStatus.agents || {};
                    const languageDetectionAgent = agents.language_detection;
                    const translationAgent = agents.translation;
                    
                    let languageInfo = '';
                    if (languageDetectionAgent && translationAgent) {
                        languageInfo = `
                         <p><strong>Language Detection:</strong> Enabled</p>
                         <p><strong>Translation Support:</strong> Enabled (German, French, Italian, Portuguese, Hindi, Spanish → English)</p>
                         <p><strong>Ollama Model:</strong> ${status.ollama_model || 'llama3.2:latest'}</p>`;
                    } else {
                        languageInfo = '<p><strong>Language Detection:</strong> Not Available</p>';
                    }
                    
                    document.getElementById('systemStatus').innerHTML = 
                        `<p><strong>Mode:</strong> ${processingMode}</p>
                         <p><strong>Graph Processing:</strong> ${mcpEnabled ? 'Enabled' : 'Disabled'}</p>
                         <p><strong>Ollama:</strong> ${ollamaEnabled ? 'Enabled' : 'Disabled'}</p>
                         <p><strong>Orchestrator:</strong> ${mcpServer}</p>
                         <p><strong>Enhancement:</strong> ${status.use_enhancement ? 'Enabled' : 'Disabled'}</p>
                         <p><strong>Total Agents:</strong> ${graphStatus.agent_count || 'Unknown'}</p>`;
                    
                    // Update language capabilities section
                    if (languageDetectionAgent && translationAgent) {
                        document.getElementById('languageStatus').innerHTML = 
                            `<p><strong>✅ Language Detection:</strong> Enabled</p>
                             <p><strong>🌐 Translation Support:</strong> Enabled</p>
                             <p><strong>📝 Supported Languages:</strong> German, French, Italian, Portuguese, Hindi, Spanish → English</p>
                             <p><strong>🤖 Ollama Model:</strong> ${status.ollama_model || 'llama3.2:latest'}</p>
                             <p><strong>💡 Note:</strong> Upload receipts in any supported language and they will be automatically detected and translated to English for processing.</p>`;
                    } else {
                        document.getElementById('languageStatus').innerHTML = 
                            `<p><strong>❌ Language Detection:</strong> Not Available</p>
                             <p><strong>❌ Translation Support:</strong> Not Available</p>`;
                    }
                } catch (error) {
                    console.error('Error fetching system status:', error);
                    document.getElementById('systemStatus').innerHTML = 'Error loading status: ' + error.message;
                }
            }
            
            // Handle file upload with background processing
            document.getElementById('uploadForm').onsubmit = async function(e) {
                e.preventDefault();
                console.log('Form submitted');
                
                const files = document.getElementById('files').files;
                console.log('Files selected:', files.length);
                if (files.length === 0) return;
                
                const formData = new FormData();
                for (let file of files) {
                    formData.append('files', file);
                }
                
                document.getElementById('processingStatus').innerHTML = 'Submitting for background processing...';
                document.getElementById('progressBar').style.width = '0%';
                
                try {
                    console.log('Starting upload...');
                    const response = await fetch('/upload', {
                        method: 'POST',
                        body: formData
                    });
                    
                    console.log('Response status:', response.status);
                    if (response.ok) {
                        const result = await response.json();
                        console.log('Upload result:', result);
                        
                        document.getElementById('processingStatus').innerHTML = 
                            `Submitted ${result.job_ids.length} files for background processing`;
                        
                        // Refresh jobs list
                        setTimeout(() => {
                            refreshJobs();
                            fetchStatus();
                        }, 1000);
                        
                    } else {
                        document.getElementById('processingStatus').innerHTML = 'Upload failed';
                    }
                } catch (error) {
                    document.getElementById('processingStatus').innerHTML = 'Error: ' + error.message;
                }
            };
            
            // Refresh background jobs
            async function refreshJobs() {
                try {
                    const response = await fetch('/jobs?limit=10');
                    if (response.ok) {
                        const data = await response.json();
                        const jobs = data.jobs || [];
                        
                        let jobsHtml = '<h3 style="color: #007bff; margin-bottom: 20px;">🔄 Recent Background Jobs</h3>';
                        if (jobs.length === 0) {
                            jobsHtml += '<div style="text-align: center; padding: 20px; color: #666;">⏳ No recent jobs</div>';
                        } else {
                            jobsHtml += '<div style="display: grid; gap: 15px;">';
                            
                            for (const job of jobs) {
                                const statusColor = job.status === 'completed' ? '#28a745' : 
                                                  job.status === 'failed' ? '#dc3545' : 
                                                  job.status === 'processing' ? '#ffc107' : '#6c757d';
                                const statusIcon = job.status === 'completed' ? '✅' : 
                                                 job.status === 'failed' ? '❌' : 
                                                 job.status === 'processing' ? '⏳' : '⏸️';
                                const progressBarWidth = job.progress || 0;
                                const processingTime = job.processing_time ? 
                                    `${job.processing_time.toFixed(1)}s` : 'N/A';
                                
                                jobsHtml += `
                                    <div style="background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%); 
                                                padding: 15px; border-radius: 8px; border-left: 4px solid ${statusColor}; 
                                                box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                                            <div style="font-size: 16px; font-weight: bold;">
                                                📄 ${job.filename}
                                            </div>
                                            <div style="display: flex; align-items: center; gap: 10px;">
                                                <span style="color: ${statusColor}; font-weight: bold;">
                                                    ${statusIcon} ${job.status}
                                                </span>
                                                <span style="color: #666; font-size: 14px;">
                                                    ⏱️ ${processingTime}
                                                </span>
                                            </div>
                                        </div>
                                        
                                        <div style="margin-bottom: 10px;">
                                            <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                                                <span style="font-size: 14px; color: #666;">Progress</span>
                                                <span style="font-size: 14px; color: #666;">${progressBarWidth}%</span>
                                            </div>
                                            <div style="background: #e9ecef; border-radius: 10px; height: 8px; overflow: hidden;">
                                                <div style="background: ${statusColor}; height: 100%; width: ${progressBarWidth}%; 
                                                            transition: width 0.3s ease; border-radius: 10px;"></div>
                                            </div>
                                        </div>
                                        
                                        <div style="display: flex; justify-content: space-between; align-items: center; font-size: 14px; color: #666;">
                                            <span>🔄 ${job.current_phase || 'Initializing'}</span>
                                            <span>📅 ${new Date(job.created_at).toLocaleString()}</span>
                                        </div>
                                        
                                        ${job.message ? `
                                            <div style="margin-top: 10px; padding: 8px; background: #f8f9fa; border-radius: 5px; 
                                                        border-left: 3px solid ${statusColor}; font-size: 13px; color: #495057;">
                                                💬 ${job.message}
                                            </div>
                                        ` : ''}
                                    </div>
                                `;
                            }
                            jobsHtml += '</div>';
                        }
                        
                        document.getElementById('jobsList').innerHTML = jobsHtml;
                    }
                } catch (error) {
                    console.error('Failed to refresh jobs:', error);
                    document.getElementById('jobsList').innerHTML = 
                        '<div style="text-align: center; padding: 20px; color: #dc3545;">❌ Failed to load jobs</div>';
                }
            }
            
            function updateProcessingStatus(update) {
                console.log('Received update:', update);
                const statusDiv = document.getElementById('processingStatus');
                const progressBar = document.getElementById('progressBar');
                
                if (update.step) {
                    statusDiv.innerHTML = `${update.step.toUpperCase()}: ${update.message || update.status}`;
                } else if (update.status) {
                    statusDiv.innerHTML = update.message || update.status;
                }
                
                if (update.status === 'completed') {
                    progressBar.style.width = '100%';
                    fetchRecentResults();
                } else if (update.status === 'processing') {
                    progressBar.style.width = '50%';
                }
            }
            
            async function fetchRecentResults() {
                try {
                    console.log('Fetching recent results...');
                    const response = await fetch('/receipts');
                    console.log('Receipts response status:', response.status);
                    
                    if (!response.ok) {
                        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                    }
                    
                    const receipts = await response.json();
                    console.log('Receipts data:', receipts);
                    
                    if (receipts.length === 0) {
                        document.getElementById('recentResults').innerHTML = 
                            '<div style="text-align: center; padding: 20px; color: #666;">📄 No receipts processed yet</div>';
                    } else {
                        document.getElementById('recentResults').innerHTML = 
                            receipts.map(receipt => {
                                const statusColor = receipt.processing_status === 'completed' ? '#28a745' : 
                                                  receipt.processing_status === 'failed' ? '#dc3545' : '#ffc107';
                                const statusIcon = receipt.processing_status === 'completed' ? '✅' : 
                                                 receipt.processing_status === 'failed' ? '❌' : '⏳';
                                const processingTime = receipt.processing_time ? 
                                    `${receipt.processing_time.toFixed(1)}s` : 'N/A';
                                
                                return `
                                    <div style="background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%); 
                                                padding: 15px; margin: 10px 0; border-radius: 8px; 
                                                border-left: 4px solid ${statusColor}; box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                                                transition: transform 0.2s, box-shadow 0.2s; cursor: pointer;"
                                         onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 8px rgba(0,0,0,0.15)'"
                                         onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 2px 4px rgba(0,0,0,0.1)'"
                                         onclick="viewReceipt('${receipt.filename}')">
                                        <div style="display: flex; align-items: center; justify-content: space-between;">
                                            <div style="flex: 1;">
                                                <div style="font-size: 16px; margin-bottom: 5px;">
                                                    📄 <strong>${receipt.filename}</strong>
                                                </div>
                                                <div style="color: #666; font-size: 14px; margin-bottom: 5px;">
                                                    ${statusIcon} <span style="color: ${statusColor}; font-weight: bold;">${receipt.processing_status}</span>
                                                    • ⏱️ ${processingTime} • 📅 ${new Date(receipt.upload_time).toLocaleString()}
                                                </div>
                                                <div style="font-size: 12px; color: #888;">
                                                    Click to view receipt details and display
                                                </div>
                                            </div>
                                            <div style="font-size: 20px; color: ${statusColor}; margin-left: 15px;">→</div>
                                        </div>
                                    </div>
                                `;
                            }).join('');
                    }
                } catch (error) {
                    console.error('Error fetching recent results:', error);
                    document.getElementById('recentResults').innerHTML = 
                        '<div style="text-align: center; padding: 20px; color: #dc3545;">❌ Error loading results: ' + error.message + '</div>';
                }
            }
            
            // View receipt details
            async function viewReceipt(filename) {
                try {
                    // Get receipt details
                    const receiptResponse = await fetch(`/receipt/${encodeURIComponent(filename)}`);
                    const displayResponse = await fetch(`/display/${encodeURIComponent(filename)}`);
                    
                    let receiptData = null;
                    let displayData = null;
                    
                    if (receiptResponse.ok) {
                        receiptData = await receiptResponse.json();
                    }
                    
                    if (displayResponse.ok) {
                        displayData = await displayResponse.json();
                    }
                    
                    // Create modal-like display
                    const modalHtml = `
                        <div id="receiptModal" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; 
                             background: rgba(0,0,0,0.7); z-index: 1000; display: flex; align-items: center; justify-content: center;">
                            <div style="background: white; border-radius: 10px; padding: 20px; margin: 20px; 
                                      max-width: 95%; max-height: 95%; overflow-y: auto; box-shadow: 0 10px 30px rgba(0,0,0,0.3);">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                                    <h2 style="margin: 0; color: #007bff;">📄 ${filename}</h2>
                                    <button onclick="closeReceiptModal()" style="background: #dc3545; color: white; border: none; 
                                               padding: 8px 12px; border-radius: 5px; cursor: pointer; font-size: 16px;">✕</button>
                                </div>
                                
                                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                                    <!-- Receipt Details -->
                                    <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; border: 1px solid #dee2e6;">
                                        <h3 style="margin-top: 0; color: #495057;">📋 Receipt Details</h3>
                                        ${receiptData ? `
                                            <p><strong>Status:</strong> <span style="color: ${receiptData.processing_status === 'completed' ? '#28a745' : '#dc3545'}; font-weight: bold;">${receiptData.processing_status}</span></p>
                                            <p><strong>Upload Time:</strong> ${receiptData.upload_time}</p>
                                            <p><strong>Processing Time:</strong> ${receiptData.processing_time || 'N/A'} seconds</p>
                                            <p><strong>Ollama Enhanced:</strong> ${receiptData.ollama_enhanced ? 'Yes' : 'No'}</p>
                                        ` : '<p style="color: #dc3545;">❌ Receipt details not available</p>'}
                                    </div>
                                    
                                    <!-- Display Data -->
                                    <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; border: 1px solid #dee2e6;">
                                        <h3 style="margin-top: 0; color: #495057;">🖼️ Display Data</h3>
                                        ${displayData ? `
                                            <p><strong>Language:</strong> ${displayData.language}</p>
                                            <p><strong>Translation Status:</strong> ${displayData.translation_status}</p>
                                            <div style="background: white; padding: 10px; border-radius: 5px; border: 1px solid #dee2e6; margin-top: 10px;">
                                                <strong>Formatted Data:</strong><br>
                                                <div style="margin-top: 5px;">${displayData.formatted_data}</div>
                                            </div>
                                        ` : '<p style="color: #dc3545;">❌ Display data not available</p>'}
                                    </div>
                                </div>
                                
                                ${receiptData && receiptData.processing_result ? `
                                    <details style="margin-top: 20px;">
                                        <summary style="font-weight: bold; font-size: 16px; cursor: pointer; color: #007bff;">
                                            🔍 Processing Result Details
                                        </summary>
                                        <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin-top: 10px; 
                                                  max-height: 300px; overflow-y: auto; border: 1px solid #dee2e6;">
                                            <pre style="margin: 0; white-space: pre-wrap; font-family: 'Courier New', monospace; font-size: 11px;">${JSON.stringify(receiptData.processing_result, null, 2)}</pre>
                                        </div>
                                    </details>
                                ` : ''}
                            </div>
                        </div>
                    `;
                    
                    // Remove existing modal if any
                    const existingModal = document.getElementById('receiptModal');
                    if (existingModal) {
                        existingModal.remove();
                    }
                    
                    // Add new modal
                    document.body.insertAdjacentHTML('beforeend', modalHtml);
                    
                } catch (error) {
                    alert('Error loading receipt: ' + error.message);
                }
            }
            
            // Close receipt modal
            function closeReceiptModal() {
                const modal = document.getElementById('receiptModal');
                if (modal) {
                    modal.remove();
                }
            }
            
            // Get receipt details
            async function getReceiptDetails() {
                const filename = document.getElementById('receiptFilename').value.trim();
                if (!filename) {
                    document.getElementById('receiptDetails').innerHTML = 'Please enter a filename';
                    return;
                }
                
                try {
                    const response = await fetch(`/receipt/${encodeURIComponent(filename)}`);
                    if (response.ok) {
                        const receipt = await response.json();
                        document.getElementById('receiptDetails').innerHTML = `
                            <div style="background: #f9f9f9; padding: 15px; border-radius: 5px; margin: 10px 0;">
                                <h3>Receipt: ${receipt.filename}</h3>
                                <p><strong>Status:</strong> ${receipt.processing_status}</p>
                                <p><strong>Upload Time:</strong> ${receipt.upload_time}</p>
                                <p><strong>Processing Time:</strong> ${receipt.processing_time || 'N/A'} seconds</p>
                                <p><strong>Ollama Enhanced:</strong> ${receipt.ollama_enhanced ? 'Yes' : 'No'}</p>
                                ${receipt.processing_result ? `
                                    <details>
                                        <summary><strong>Processing Result</strong></summary>
                                        <pre style="background: #fff; padding: 10px; overflow-x: auto;">${JSON.stringify(receipt.processing_result, null, 2)}</pre>
                                    </details>
                                ` : ''}
                            </div>
                        `;
                    } else {
                        document.getElementById('receiptDetails').innerHTML = 'Receipt not found';
                    }
                } catch (error) {
                    document.getElementById('receiptDetails').innerHTML = 'Error: ' + error.message;
                }
            }
            
            // Fetch available reports
            async function fetchReports() {
                try {
                    const response = await fetch('/reports');
                    if (response.ok) {
                        const data = await response.json();
                        if (data.reports.length === 0) {
                            document.getElementById('reportsList').innerHTML = 
                                '<div style="text-align: center; padding: 20px; color: #666;">📊 No reports available yet</div>';
                        } else {
                            document.getElementById('reportsList').innerHTML = 
                                data.reports.map(report => {
                                    const isVisualization = report.filename.includes('visualizations');
                                    const isSummary = report.filename.includes('summary');
                                    const icon = isVisualization ? '📈' : isSummary ? '📋' : '📄';
                                    const type = isVisualization ? 'Visualization Report' : isSummary ? 'Summary Report' : 'Analysis Report';
                                    const sizeKB = Math.round(report.size / 1024);
                                    
                                    return `
                                        <div style="background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); 
                                                    padding: 15px; margin: 10px 0; border-radius: 8px; 
                                                    border-left: 4px solid #007bff; box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                                                    transition: transform 0.2s, box-shadow 0.2s; cursor: pointer;"
                                             onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 8px rgba(0,0,0,0.15)'"
                                             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 2px 4px rgba(0,0,0,0.1)'"
                                             onclick="viewReport('${report.filename}')">
                                            <div style="display: flex; align-items: center; justify-content: space-between;">
                                                <div>
                                                    <div style="font-size: 18px; margin-bottom: 5px;">
                                                        ${icon} <strong>${report.filename}</strong>
                                                    </div>
                                                    <div style="color: #666; font-size: 14px; margin-bottom: 8px;">
                                                        📊 ${type} • 📏 ${sizeKB} KB • 📅 ${new Date(report.modified).toLocaleString()}
                                                    </div>
                                                    <div style="font-size: 12px; color: #888;">
                                                        Click to view detailed report
                                                    </div>
                                                </div>
                                                <div style="font-size: 24px; color: #007bff;">→</div>
                                            </div>
                                        </div>
                                    `;
                                }).join('');
                        }
                    } else {
                        document.getElementById('reportsList').innerHTML = 
                            '<div style="text-align: center; padding: 20px; color: #dc3545;">❌ Error loading reports</div>';
                    }
                } catch (error) {
                    document.getElementById('reportsList').innerHTML = 
                        '<div style="text-align: center; padding: 20px; color: #dc3545;">❌ Error: ' + error.message + '</div>';
                }
            }
            
            // View report details
            async function viewReport(filename) {
                try {
                    const response = await fetch(`/report/${encodeURIComponent(filename)}`);
                    if (response.ok) {
                        const report = await response.json();
                        
                        // Create modal-like display
                        const modalHtml = `
                            <div id="reportModal" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; 
                                 background: rgba(0,0,0,0.7); z-index: 1000; display: flex; align-items: center; justify-content: center;">
                                <div style="background: white; border-radius: 10px; padding: 20px; margin: 20px; 
                                          max-width: 90%; max-height: 90%; overflow-y: auto; box-shadow: 0 10px 30px rgba(0,0,0,0.3);">
                                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                                        <h2 style="margin: 0; color: #007bff;">📊 ${report.filename}</h2>
                                        <button onclick="closeReportModal()" style="background: #dc3545; color: white; border: none; 
                                                   padding: 8px 12px; border-radius: 5px; cursor: pointer; font-size: 16px;">✕</button>
                                    </div>
                                    <div style="margin-bottom: 15px;">
                                        <p><strong>📏 Size:</strong> ${Math.round(report.size / 1024)} KB</p>
                                        <p><strong>📅 Modified:</strong> ${new Date(report.modified).toLocaleString()}</p>
                                    </div>
                                    <details open style="margin-top: 20px;">
                                        <summary style="font-weight: bold; font-size: 16px; cursor: pointer; color: #007bff;">
                                            📋 Report Data
                                        </summary>
                                        <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin-top: 10px; 
                                                  max-height: 400px; overflow-y: auto; border: 1px solid #dee2e6;">
                                            <pre style="margin: 0; white-space: pre-wrap; font-family: 'Courier New', monospace; font-size: 12px;">${JSON.stringify(report.data, null, 2)}</pre>
                                        </div>
                                    </details>
                                </div>
                            </div>
                        `;
                        
                        // Remove existing modal if any
                        const existingModal = document.getElementById('reportModal');
                        if (existingModal) {
                            existingModal.remove();
                        }
                        
                        // Add new modal
                        document.body.insertAdjacentHTML('beforeend', modalHtml);
                        
                    } else {
                        alert('Report not found or error loading report');
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }
            
            // Close report modal
            function closeReportModal() {
                const modal = document.getElementById('reportModal');
                if (modal) {
                    modal.remove();
                }
            }
            
            // Get report details
            async function getReportDetails() {
                const filename = document.getElementById('reportFilename').value.trim();
                if (!filename) {
                    document.getElementById('reportDetails').innerHTML = 'Please enter a filename';
                    return;
                }
                
                try {
                    const response = await fetch(`/report/${encodeURIComponent(filename)}`);
                    if (response.ok) {
                        const report = await response.json();
                        document.getElementById('reportDetails').innerHTML = `
                            <div style="background: #f9f9f9; padding: 15px; border-radius: 5px; margin: 10px 0;">
                                <h3>Report: ${report.filename}</h3>
                                <p><strong>Size:</strong> ${report.size} bytes</p>
                                <p><strong>Modified:</strong> ${new Date(report.modified).toLocaleString()}</p>
                                <details>
                                    <summary><strong>Report Data</strong></summary>
                                    <pre style="background: #fff; padding: 10px; overflow-x: auto; max-height: 400px; overflow-y: auto;">${JSON.stringify(report.data, null, 2)}</pre>
                                </details>
                            </div>
                        `;
                    } else {
                        document.getElementById('reportDetails').innerHTML = 'Report not found';
                    }
                } catch (error) {
                    document.getElementById('reportDetails').innerHTML = 'Error: ' + error.message;
                }
            }
            
            // Get display result
            async function getDisplayResult() {
                const filename = document.getElementById('displayFilename').value.trim();
                if (!filename) {
                    document.getElementById('displayResult').innerHTML = 'Please enter a filename';
                    return;
                }
                
                try {
                    const response = await fetch(`/display/${encodeURIComponent(filename)}`);
                    if (response.ok) {
                        const display = await response.json();
                        document.getElementById('displayResult').innerHTML = `
                            <div style="background: #f9f9f9; padding: 15px; border-radius: 5px; margin: 10px 0;">
                                <h3>Formatted Receipt: ${display.filename}</h3>
                                <p><strong>Status:</strong> ${display.status}</p>
                                <p><strong>Language:</strong> ${display.language || 'Unknown'}</p>
                                <p><strong>Translation:</strong> ${display.translation_status || 'Not available'}</p>
                                <details>
                                    <summary><strong>Formatted Receipt Data</strong></summary>
                                    <div style="background: #fff; padding: 10px; border-radius: 3px; margin: 10px 0;">
                                        ${display.formatted_data ? display.formatted_data : 'No formatted data available'}
                                    </div>
                                </details>
                                <details>
                                    <summary><strong>Raw Display Data</strong></summary>
                                    <pre style="background: #fff; padding: 10px; overflow-x: auto; max-height: 400px; overflow-y: auto;">${JSON.stringify(display.data, null, 2)}</pre>
                                </details>
                            </div>
                        `;
                    } else {
                        document.getElementById('displayResult').innerHTML = 'Display result not found';
                    }
                } catch (error) {
                    document.getElementById('displayResult').innerHTML = 'Error: ' + error.message;
                }
            }
            
            // Initial load
            fetchStatus();
            fetchRecentResults();
            refreshJobs();
            fetchReports();
        </script>
    </body>
    </html>
    """


@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """Upload and process PDF files with background processing."""
    print(f"DEBUG: Upload endpoint called with {len(files)} files")
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    # Save uploaded files
    saved_paths = []
    for file in files:
        print(f"DEBUG: Processing file {file.filename}")
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail=f"File {file.filename} is not a PDF")
        
        file_path = os.path.join(UPLOADS_DIR, file.filename)
        print(f"DEBUG: Saving file to {file_path}")
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        saved_paths.append(file_path)
        print(f"DEBUG: File saved to {file_path}")
    
    # Submit jobs for background processing
    background_processor = get_background_processor()
    job_ids = []
    
    for file_path in saved_paths:
        filename = os.path.basename(file_path)
        job_id = await background_processor.submit_job(filename, file_path, orchestrator)
        job_ids.append(job_id)
    
    # Return job IDs for status tracking
    return {
        "status": "submitted",
        "message": f"Submitted {len(job_ids)} files for background processing",
        "job_ids": job_ids,
        "files": [os.path.basename(path) for path in saved_paths],
        "timestamp": datetime.now().isoformat()
    }


@app.get("/status")
async def get_status():
    """Get system status."""
    return await orchestrator.get_system_status()

@app.get("/job/{job_id}")
async def get_job_status(job_id: str):
    """Get the status of a specific job."""
    background_processor = get_background_processor()
    job_status = background_processor.get_job_status(job_id)
    
    if job_status is None:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job_status

@app.get("/jobs")
async def get_recent_jobs(limit: int = 10):
    """Get recent background jobs."""
    background_processor = get_background_processor()
    jobs = background_processor.get_recent_jobs(limit)
    return {"jobs": jobs}

@app.post("/job/{job_id}/cancel")
async def cancel_job(job_id: str):
    """Cancel a background job."""
    background_processor = get_background_processor()
    success = await background_processor.cancel_job(job_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Job cannot be cancelled")
    
    return {"status": "cancelled", "job_id": job_id}

@app.get("/performance")
async def get_performance_metrics():
    """Get performance metrics and optimization statistics."""
    if hasattr(orchestrator, 'get_performance_metrics'):
        metrics = orchestrator.get_performance_metrics()
        return metrics
    else:
        return {"message": "Performance metrics not available for this orchestrator"}

@app.post("/cache/clear")
async def clear_cache():
    """Clear the processing cache."""
    if hasattr(orchestrator, 'clear_cache'):
        success = orchestrator.clear_cache()
        return {"status": "cleared" if success else "failed"}
    else:
        raise HTTPException(status_code=400, detail="Cache not available for this orchestrator")


@app.get("/receipts")
async def get_receipts():
    """Get list of processed receipts."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT filename, processing_status, upload_time, processing_time, ollama_enhanced
        FROM receipts 
        ORDER BY upload_time DESC 
        LIMIT 10
    ''')
    
    receipts = []
    for row in cursor.fetchall():
        receipts.append({
            'filename': row[0],
            'processing_status': row[1],
            'upload_time': row[2],
            'processing_time': row[3],
            'ollama_enhanced': bool(row[4])
        })
    
    conn.close()
    return receipts


@app.get("/receipt/{filename}")
async def get_receipt(filename: str):
    """Get detailed information for a specific receipt."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT filename, processing_status, upload_time, processing_time, 
               processing_result, ollama_enhanced
        FROM receipts 
        WHERE filename = ?
    ''', (filename,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'filename': row[0],
            'processing_status': row[1],
            'upload_time': row[2],
            'processing_time': row[3],
            'processing_result': json.loads(row[4]) if row[4] else None,
            'ollama_enhanced': bool(row[5])
        }
    else:
        raise HTTPException(status_code=404, detail="Receipt not found")


@app.get("/reports")
async def get_reports():
    """Get list of available reports."""
    reports_dir = "reports"
    if not os.path.exists(reports_dir):
        return {"reports": [], "message": "No reports directory found"}
    
    reports = []
    for filename in os.listdir(reports_dir):
        if filename.endswith('.json'):
            file_path = os.path.join(reports_dir, filename)
            file_stats = os.stat(file_path)
            reports.append({
                'filename': filename,
                'size': file_stats.st_size,
                'created': datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(file_stats.st_mtime).isoformat()
            })
    
    return {"reports": sorted(reports, key=lambda x: x['modified'], reverse=True)}


@app.get("/report/{filename}")
async def get_report(filename: str):
    """Get a specific report by filename."""
    reports_dir = "reports"
    file_path = os.path.join(reports_dir, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report not found")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            report_data = json.load(f)
        
        return {
            'filename': filename,
            'data': report_data,
            'size': os.path.getsize(file_path),
            'modified': datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading report: {str(e)}")


@app.get("/display/{filename}")
async def get_display_result(filename: str):
    """Get display result for a specific receipt."""
    try:
        # Get receipt from database
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT processing_result, processing_status 
            FROM receipts 
            WHERE filename = ?
        ''', (filename,))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            raise HTTPException(status_code=404, detail="Receipt not found")
        
        processing_result, processing_status = result
        
        if not processing_result:
            return {
                "filename": filename,
                "status": processing_status,
                "language": "Unknown",
                "translation_status": "Not available",
                "formatted_data": "No processing result available",
                "data": None
            }
        
        if not processing_result:
            return {
                "filename": filename,
                "status": processing_status,
                "language": "Unknown",
                "translation_status": "Not available",
                "formatted_data": "No processing result available",
                "data": None
            }
        
        # Parse processing result
        result_data = json.loads(processing_result)
        
        # Extract display information from execution data or display_data
        execution_data = result_data.get('execution_data', {})
        display_data = result_data.get('display_data', {})
        
        # Look for display data in multiple locations
        if not display_data:
            display_data = {
                'title': execution_data.get('title'),
                'receipt_data': execution_data.get('receipt_data'),
                'display_language': execution_data.get('display_language'),
                'original_language': execution_data.get('original_language'),
                'translation_used': execution_data.get('translation_used'),
                'processing_timestamp': execution_data.get('processing_timestamp')
            }
        
        language_info = execution_data.get('language_detection_result', {})
        translation_info = execution_data.get('translation_result', {})
        
        # Get formatted data from display output or create fallback
        formatted_data = "No display data available"
        
        if display_data and display_data.get('receipt_data') and display_data['receipt_data']:
            receipt_data = display_data['receipt_data']
            
            if isinstance(receipt_data, dict):
                # Convert dict to formatted string
                formatted_lines = []
                for key, value in receipt_data.items():
                    if value and isinstance(value, dict):
                        label = value.get('label', key)
                        val = value.get('value', 'Unknown')
                        formatted_lines.append(f"<strong>{label}:</strong> {val}")
                    elif value:
                        formatted_lines.append(f"<strong>{key}:</strong> {value}")
                formatted_data = "<br>".join(formatted_lines) if formatted_lines else "No formatted data available"
            else:
                formatted_data = str(receipt_data)
        else:
            # Create fallback formatted data from processing result
            formatted_lines = []
            formatted_lines.append(f"<strong>Status:</strong> {processing_status}")
            formatted_lines.append(f"<strong>Filename:</strong> {filename}")
            
            # Add processing information
            if result_data.get('swarm_result'):
                swarm_info = result_data['swarm_result']
                formatted_lines.append(f"<strong>Processing Method:</strong> Swarm")
                formatted_lines.append(f"<strong>Total Nodes:</strong> {swarm_info.get('total_nodes', 0)}")
                if swarm_info.get('node_history'):
                    formatted_lines.append(f"<strong>Nodes Executed:</strong> {', '.join(swarm_info['node_history'])}")
            
            if result_data.get('processing_time'):
                formatted_lines.append(f"<strong>Processing Time:</strong> {result_data['processing_time']:.2f} seconds")
            
            if result_data.get('timestamp'):
                formatted_lines.append(f"<strong>Processed At:</strong> {result_data['timestamp']}")
            
            formatted_data = "<br>".join(formatted_lines) if formatted_lines else "Processing completed successfully"
        
        return {
            "filename": filename,
            "status": processing_status,
            "language": language_info.get('detected_language', 'Unknown'),
            "translation_status": "Translated" if translation_info.get('translated_text') else "Not translated",
            "formatted_data": formatted_data,
            "data": display_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading display result: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

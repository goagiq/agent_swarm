#!/usr/bin/env python3
"""
Background Processing System with Progress Updates and Optimization
"""

import asyncio
import logging
import os
import sqlite3
import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from enum import Enum
import threading
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ProcessingStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class ProcessingJob:
    job_id: str
    filename: str
    status: ProcessingStatus
    progress: float = 0.0
    current_phase: str = ""
    message: str = ""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    processing_time: Optional[float] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'job_id': self.job_id,
            'filename': self.filename,
            'status': self.status.value,
            'progress': self.progress,
            'current_phase': self.current_phase,
            'message': self.message,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'processing_time': self.processing_time,
            'result': self.result,
            'error': self.error,
            'created_at': self.created_at.isoformat()
        }

class BackgroundProcessor:
    """Background processing system with progress tracking and optimization."""
    
    def __init__(self, db_path: str = "receipts.db"):
        self.db_path = db_path
        self.jobs: Dict[str, ProcessingJob] = {}
        self.processing_queue = asyncio.Queue()
        self.worker_tasks: List[asyncio.Task] = []
        self.max_workers = 2  # Limit concurrent processing
        self.optimization_config = {
            'parallel_scanning': True,
            'early_quality_check': True,
            'cached_ocr_results': True,
            'streaming_processing': True
        }
        
        # Initialize database
        self._init_database()
        
        # Start background workers
        self._start_workers()
    
    def _init_database(self):
        """Initialize the background processing database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create background jobs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS background_jobs (
                job_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                status TEXT NOT NULL,
                progress REAL DEFAULT 0.0,
                current_phase TEXT,
                message TEXT,
                start_time TEXT,
                end_time TEXT,
                processing_time REAL,
                result TEXT,
                error TEXT,
                created_at TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _start_workers(self):
        """Start background worker tasks."""
        for i in range(self.max_workers):
            task = asyncio.create_task(self._worker(f"worker-{i}"))
            self.worker_tasks.append(task)
            logger.info(f"Started background worker {i}")
    
    async def _worker(self, worker_name: str):
        """Background worker that processes jobs from the queue."""
        logger.info(f"Worker {worker_name} started")
        
        while True:
            try:
                # Get job from queue
                job_data = await self.processing_queue.get()
                job_id = job_data['job_id']
                file_path = job_data['file_path']
                orchestrator = job_data['orchestrator']
                
                logger.info(f"Worker {worker_name} processing job {job_id}")
                
                # Process the job
                await self._process_job(job_id, file_path, orchestrator)
                
                # Mark task as done
                self.processing_queue.task_done()
                
            except Exception as e:
                logger.error(f"Worker {worker_name} error: {str(e)}")
                await asyncio.sleep(1)  # Brief pause before retrying
    
    async def _process_job(self, job_id: str, file_path: str, orchestrator):
        """Process a single job with progress updates."""
        job = self.jobs.get(job_id)
        if not job:
            logger.error(f"Job {job_id} not found")
            return
        
        try:
            # Update job status
            job.status = ProcessingStatus.PROCESSING
            job.start_time = datetime.now()
            job.progress = 0.0
            job.current_phase = "initializing"
            job.message = "Starting processing..."
            self._save_job_to_db(job)
            
            # Process with progress tracking
            stream_result = orchestrator.process_receipt(file_path)
            phase_count = 0
            total_phases = 5  # scan, quality, analyze, verify, report
            
            # Collect all updates and final result
            all_updates = []
            final_result = None
            
            async for update in stream_result:
                # Update progress based on phase
                phase = update.get('phase', 'unknown')
                status = update.get('status', 'unknown')
                message = update.get('message', 'Processing...')
                
                # Map phases to progress percentages
                phase_progress = {
                    'swarm_init': 5,
                    'phase_1': 20,  # scan
                    'phase_2': 40,  # quality
                    'phase_3': 60,  # analyze
                    'phase_4': 80,  # verify
                    'phase_5': 90,  # report
                    'complete': 100
                }
                
                progress = phase_progress.get(phase, job.progress)
                
                # Collect update
                all_updates.append(update)
                
                # Update job
                job.progress = progress
                job.current_phase = phase
                job.message = message
                job.result = update
                
                # Save progress to database
                self._save_job_to_db(job)
                
                # Check for completion or failure
                if status in ['completed', 'failed', 'error']:
                    if status == 'completed':
                        job.status = ProcessingStatus.COMPLETED
                        job.progress = 100.0
                        job.message = "Processing completed successfully"
                        final_result = update
                    else:
                        job.status = ProcessingStatus.FAILED
                        job.error = update.get('error', 'Unknown error')
                        job.message = f"Processing failed: {job.error}"
                    
                    job.end_time = datetime.now()
                    job.processing_time = (job.end_time - job.start_time).total_seconds()
                    
                    # If completed, try to get display data
                    if status == 'completed':
                        try:
                            # Try to get display data from the orchestrator
                            display_result = await self._get_display_data(file_path, orchestrator, all_updates)
                            if display_result:
                                # Merge display data into final result
                                if final_result:
                                    final_result['display_data'] = display_result
                                    job.result = final_result
                        except Exception as display_error:
                            logger.warning(f"Failed to get display data: {str(display_error)}")
                    
                    self._save_job_to_db(job)
                    
                    # Also save to receipts table
                    self._save_to_receipts_table(job)
                    break
                
                # Small delay to prevent overwhelming the database
                await asyncio.sleep(0.1)
            
        except Exception as e:
            logger.error(f"Job {job_id} processing failed: {str(e)}")
            job.status = ProcessingStatus.FAILED
            job.error = str(e)
            job.message = f"Processing failed: {str(e)}"
            job.end_time = datetime.now()
            if job.start_time:
                job.processing_time = (job.end_time - job.start_time).total_seconds()
            self._save_job_to_db(job)
            self._save_to_receipts_table(job)
    
    def _save_job_to_db(self, job: ProcessingJob):
        """Save job status to database."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Handle JSON serialization for job.result
            serializable_result = None
            if job.result:
                try:
                    # Create a clean copy that can be serialized
                    clean_result = {}
                    for key, value in job.result.items():
                        if isinstance(value, (str, int, float, bool, type(None))):
                            clean_result[key] = value
                        elif isinstance(value, (list, tuple)):
                            clean_list = []
                            for item in value:
                                if isinstance(item, (str, int, float, bool, type(None))):
                                    clean_list.append(item)
                                else:
                                    clean_list.append(str(item))
                            clean_result[key] = clean_list
                        elif isinstance(value, dict):
                            clean_dict = {}
                            for k, v in value.items():
                                if isinstance(v, (str, int, float, bool, type(None))):
                                    clean_dict[k] = v
                                else:
                                    clean_dict[k] = str(v)
                            clean_result[key] = clean_dict
                        else:
                            clean_result[key] = str(value)
                    
                    serializable_result = json.dumps(clean_result)
                except Exception as json_error:
                    logger.error(f"JSON serialization failed for job {job.job_id}: {str(json_error)}")
                    # Create a minimal result
                    minimal_result = {
                        'status': job.status.value,
                        'error': f'JSON serialization failed: {str(json_error)}',
                        'timestamp': datetime.now().isoformat()
                    }
                    serializable_result = json.dumps(minimal_result)
            
            cursor.execute('''
                INSERT OR REPLACE INTO background_jobs 
                (job_id, filename, status, progress, current_phase, message, 
                 start_time, end_time, processing_time, result, error, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                job.job_id, job.filename, job.status.value, job.progress,
                job.current_phase, job.message,
                job.start_time.isoformat() if job.start_time else None,
                job.end_time.isoformat() if job.end_time else None,
                job.processing_time,
                serializable_result,
                job.error, job.created_at.isoformat()
            ))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Failed to save job to database: {str(e)}")
    
    async def _get_display_data(self, file_path: str, orchestrator, all_updates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Get display data for a processed file."""
        try:
            # Try to get display data from the orchestrator if it has a display method
            if hasattr(orchestrator, 'get_display_data'):
                return await orchestrator.get_display_data(file_path)
            
            # Try to get display data from the base orchestrator
            if hasattr(orchestrator, 'base_orchestrator') and hasattr(orchestrator.base_orchestrator, 'get_display_data'):
                return await orchestrator.base_orchestrator.get_display_data(file_path)
            
            # If no display method available, try to create display data from available information
            display_data = {
                'title': f"Receipt: {os.path.basename(file_path)}",
                'receipt_data': {},
                'display_language': 'English',
                'original_language': 'Unknown',
                'translation_used': False,
                'processing_timestamp': datetime.now().isoformat()
            }
            
            # Try to extract information from updates
            for update in all_updates:
                if 'swarm_result' in update:
                    display_data['receipt_data']['status'] = 'Processed via Swarm'
                    display_data['receipt_data']['total_nodes'] = update['swarm_result'].get('total_nodes', 0)
                if 'message' in update:
                    display_data['receipt_data']['processing_message'] = update['message']
            
            return display_data
            
        except Exception as e:
            logger.error(f"Failed to get display data: {str(e)}")
            return None
    
    def _save_to_receipts_table(self, job: ProcessingJob):
        """Save final result to receipts table."""
        try:
            from main import save_receipt_result
            
            status = 'completed' if job.status == ProcessingStatus.COMPLETED else 'failed'
            save_receipt_result(
                job.filename, 
                status, 
                job.result, 
                job.processing_time, 
                False  # ollama_enhanced
            )
        except Exception as e:
            logger.error(f"Failed to save to receipts table: {str(e)}")
    
    async def submit_job(self, filename: str, file_path: str, orchestrator) -> str:
        """Submit a job for background processing."""
        job_id = str(uuid.uuid4())
        
        # Create job
        job = ProcessingJob(
            job_id=job_id,
            filename=filename,
            status=ProcessingStatus.PENDING,
            message="Job submitted, waiting to start..."
        )
        
        # Store job
        self.jobs[job_id] = job
        self._save_job_to_db(job)
        
        # Add to processing queue
        await self.processing_queue.put({
            'job_id': job_id,
            'file_path': file_path,
            'orchestrator': orchestrator
        })
        
        logger.info(f"Submitted job {job_id} for {filename}")
        return job_id
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get the status of a specific job."""
        job = self.jobs.get(job_id)
        if job:
            return job.to_dict()
        
        # Try to get from database
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT job_id, filename, status, progress, current_phase, message,
                       start_time, end_time, processing_time, result, error, created_at
                FROM background_jobs WHERE job_id = ?
            ''', (job_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'job_id': row[0],
                    'filename': row[1],
                    'status': row[2],
                    'progress': row[3],
                    'current_phase': row[4],
                    'message': row[5],
                    'start_time': row[6],
                    'end_time': row[7],
                    'processing_time': row[8],
                    'result': json.loads(row[9]) if row[9] else None,
                    'error': row[10],
                    'created_at': row[11]
                }
        except Exception as e:
            logger.error(f"Failed to get job status from database: {str(e)}")
        
        return None
    
    def get_recent_jobs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent jobs."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT job_id, filename, status, progress, current_phase, message,
                       start_time, end_time, processing_time, created_at
                FROM background_jobs 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [{
                'job_id': row[0],
                'filename': row[1],
                'status': row[2],
                'progress': row[3],
                'current_phase': row[4],
                'message': row[5],
                'start_time': row[6],
                'end_time': row[7],
                'processing_time': row[8],
                'created_at': row[9]
            } for row in rows]
        except Exception as e:
            logger.error(f"Failed to get recent jobs: {str(e)}")
            return []
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a job if it's still pending or processing."""
        job = self.jobs.get(job_id)
        if job and job.status in [ProcessingStatus.PENDING, ProcessingStatus.PROCESSING]:
            job.status = ProcessingStatus.CANCELLED
            job.message = "Job cancelled by user"
            job.end_time = datetime.now()
            if job.start_time:
                job.processing_time = (job.end_time - job.start_time).total_seconds()
            self._save_job_to_db(job)
            return True
        return False
    
    async def shutdown(self):
        """Shutdown the background processor."""
        logger.info("Shutting down background processor...")
        
        # Cancel all worker tasks
        for task in self.worker_tasks:
            task.cancel()
        
        # Wait for all tasks to complete
        await asyncio.gather(*self.worker_tasks, return_exceptions=True)
        
        logger.info("Background processor shutdown complete")

# Global instance
background_processor = None

def get_background_processor() -> BackgroundProcessor:
    """Get the global background processor instance."""
    global background_processor
    if background_processor is None:
        background_processor = BackgroundProcessor()
    return background_processor 
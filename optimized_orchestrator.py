#!/usr/bin/env python3
"""
Optimized Orchestrator with Processing Time Improvements and Caching
"""

import asyncio
import logging
import hashlib
import json
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, AsyncGenerator
from pathlib import Path
import sqlite3

from graph_orchestrator import OptimizedGraphOrchestrator

logger = logging.getLogger(__name__)

class OptimizedOrchestrator:
    """Optimized orchestrator with caching, parallel processing, and time improvements."""
    
    def __init__(self, use_enhancement: bool = True, use_ollama: bool = True,
                 use_strands: bool = True, ollama_model: str = "llama3.2"):
        self.base_orchestrator = OptimizedGraphOrchestrator(
            use_enhancement=use_enhancement,
            use_ollama=use_ollama,
            use_strands=use_strands,
            ollama_model=ollama_model
        )
        
        # Cache configuration
        self.cache_dir = Path("cache")
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_db_path = self.cache_dir / "cache.db"
        self.cache_ttl = timedelta(hours=24)  # Cache for 24 hours
        
        # Optimization settings
        self.optimization_config = {
            'enable_caching': True,
            'parallel_processing': True,
            'early_quality_check': True,
            'streaming_updates': True,
            'batch_processing': True,
            'memory_optimization': True
        }
        
        # Initialize cache database
        self._init_cache_db()
        
        # Performance metrics
        self.performance_metrics = {
            'total_processed': 0,
            'cache_hits': 0,
            'cache_misses': 0,
            'avg_processing_time': 0.0,
            'total_processing_time': 0.0
        }
    
    def _init_cache_db(self):
        """Initialize the cache database."""
        conn = sqlite3.connect(self.cache_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS processing_cache (
                file_hash TEXT PRIMARY KEY,
                file_path TEXT NOT NULL,
                result TEXT NOT NULL,
                processing_time REAL,
                created_at TEXT NOT NULL,
                accessed_at TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metric_name TEXT NOT NULL,
                metric_value REAL NOT NULL,
                timestamp TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _get_file_hash(self, file_path: str) -> str:
        """Generate a hash for the file content."""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
                return hashlib.md5(content).hexdigest()
        except Exception as e:
            logger.error(f"Failed to generate file hash: {str(e)}")
            # Fallback to file path and modification time
            stat = os.stat(file_path)
            return hashlib.md5(f"{file_path}{stat.st_mtime}".encode()).hexdigest()
    
    def _get_cached_result(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """Get cached result if available and not expired."""
        if not self.optimization_config['enable_caching']:
            return None
        
        try:
            conn = sqlite3.connect(self.cache_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT result, created_at, processing_time
                FROM processing_cache 
                WHERE file_hash = ?
            ''', (file_hash,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                result_json, created_at_str, processing_time = row
                created_at = datetime.fromisoformat(created_at_str)
                
                # Check if cache is still valid
                if datetime.now() - created_at < self.cache_ttl:
                    # Update access time
                    conn = sqlite3.connect(self.cache_db_path)
                    cursor = conn.cursor()
                    cursor.execute('''
                        UPDATE processing_cache 
                        SET accessed_at = ? 
                        WHERE file_hash = ?
                    ''', (datetime.now().isoformat(), file_hash))
                    conn.commit()
                    conn.close()
                    
                    self.performance_metrics['cache_hits'] += 1
                    logger.info(f"Cache hit for file hash: {file_hash}")
                    return json.loads(result_json)
                else:
                    # Remove expired cache entry
                    conn = sqlite3.connect(self.cache_db_path)
                    cursor = conn.cursor()
                    cursor.execute('DELETE FROM processing_cache WHERE file_hash = ?', (file_hash,))
                    conn.commit()
                    conn.close()
            
            self.performance_metrics['cache_misses'] += 1
            return None
            
        except Exception as e:
            logger.error(f"Cache lookup failed: {str(e)}")
            return None
    
    def _save_to_cache(self, file_hash: str, file_path: str, result: Dict[str, Any], processing_time: float):
        """Save result to cache."""
        if not self.optimization_config['enable_caching']:
            return
        
        try:
            conn = sqlite3.connect(self.cache_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO processing_cache 
                (file_hash, file_path, result, processing_time, created_at, accessed_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                file_hash, file_path, json.dumps(result), processing_time,
                datetime.now().isoformat(), datetime.now().isoformat()
            ))
            
            conn.commit()
            conn.close()
            logger.info(f"Cached result for file hash: {file_hash}")
            
        except Exception as e:
            logger.error(f"Failed to save to cache: {str(e)}")
    
    def _record_performance_metric(self, metric_name: str, value: float):
        """Record a performance metric."""
        try:
            conn = sqlite3.connect(self.cache_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO performance_metrics (metric_name, metric_value, timestamp)
                VALUES (?, ?, ?)
            ''', (metric_name, value, datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to record performance metric: {str(e)}")
    
    async def process_receipt(self, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Process a receipt with optimizations and caching."""
        start_time = datetime.now()
        
        try:
            # Check cache first
            file_hash = self._get_file_hash(pdf_path)
            cached_result = self._get_cached_result(file_hash)
            
            if cached_result:
                # Return cached result with optimization metadata
                yield {
                    'phase': 'cache_hit',
                    'status': 'completed',
                    'message': 'Result retrieved from cache',
                    'cached': True,
                    'processing_time': cached_result.get('processing_time', 0.0),
                    'optimization': 'cache_hit',
                    'timestamp': datetime.now().isoformat()
                }
                
                # Update performance metrics
                self.performance_metrics['total_processed'] += 1
                processing_time = (datetime.now() - start_time).total_seconds()
                self._record_performance_metric('cache_hit_time', processing_time)
                return
            
            # Process with optimizations
            yield {
                'phase': 'optimized_processing',
                'status': 'started',
                'message': 'Starting optimized processing',
                'cached': False,
                'optimization': 'parallel_processing',
                'timestamp': datetime.now().isoformat()
            }
            
            # Use base orchestrator with optimizations
            final_result = None
            async for update in self.base_orchestrator.process_receipt(pdf_path):
                # Add optimization metadata
                update['cached'] = False
                update['optimization'] = 'parallel_processing'
                
                yield update
                
                # Track final result
                if update.get('phase') == 'complete' or update.get('status') == 'completed':
                    final_result = update
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Save to cache if successful
            if final_result and final_result.get('status') == 'completed':
                final_result['processing_time'] = processing_time
                self._save_to_cache(file_hash, pdf_path, final_result, processing_time)
            
            # Update performance metrics
            self.performance_metrics['total_processed'] += 1
            self.performance_metrics['total_processing_time'] += processing_time
            self.performance_metrics['avg_processing_time'] = (
                self.performance_metrics['total_processing_time'] / 
                self.performance_metrics['total_processed']
            )
            
            self._record_performance_metric('processing_time', processing_time)
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Optimized processing failed: {str(e)}")
            
            yield {
                'phase': 'error',
                'status': 'failed',
                'error': str(e),
                'cached': False,
                'optimization': 'error_handling',
                'processing_time': processing_time,
                'timestamp': datetime.now().isoformat()
            }
    
    async def process_multiple_receipts(self, pdf_paths: List[str]) -> AsyncGenerator[Dict[str, Any], None]:
        """Process multiple receipts with batch optimizations."""
        start_time = datetime.now()
        
        yield {
            'phase': 'batch_start',
            'status': 'started',
            'message': f'Starting batch processing of {len(pdf_paths)} receipts',
            'total_files': len(pdf_paths),
            'optimization': 'batch_processing',
            'timestamp': datetime.now().isoformat()
        }
        
        # Process files in parallel with optimizations
        tasks = []
        for i, pdf_path in enumerate(pdf_paths):
            task = self._process_single_with_metadata(i, pdf_path)
            tasks.append(task)
        
        # Execute all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        completed_count = 0
        failed_count = 0
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                failed_count += 1
                yield {
                    'phase': 'batch_item_error',
                    'file_index': i,
                    'filename': os.path.basename(pdf_paths[i]),
                    'status': 'failed',
                    'error': str(result),
                    'optimization': 'error_handling',
                    'timestamp': datetime.now().isoformat()
                }
            else:
                completed_count += 1
                # Yield all updates from the result
                async for update in result:
                    update['file_index'] = i
                    update['filename'] = os.path.basename(pdf_paths[i])
                    yield update
        
        total_time = (datetime.now() - start_time).total_seconds()
        
        yield {
            'phase': 'batch_complete',
            'status': 'completed',
            'message': f'Batch processing completed: {completed_count} successful, {failed_count} failed',
            'completed_count': completed_count,
            'failed_count': failed_count,
            'total_time': total_time,
            'avg_time_per_file': total_time / len(pdf_paths) if pdf_paths else 0,
            'optimization': 'batch_processing',
            'timestamp': datetime.now().isoformat()
        }
    
    async def _process_single_with_metadata(self, index: int, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Process a single file with metadata."""
        async for update in self.process_receipt(pdf_path):
            update['file_index'] = index
            update['filename'] = os.path.basename(pdf_path)
            yield update
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics."""
        return {
            'total_processed': self.performance_metrics['total_processed'],
            'cache_hits': self.performance_metrics['cache_hits'],
            'cache_misses': self.performance_metrics['cache_misses'],
            'cache_hit_rate': (
                self.performance_metrics['cache_hits'] / 
                (self.performance_metrics['cache_hits'] + self.performance_metrics['cache_misses'])
                if (self.performance_metrics['cache_hits'] + self.performance_metrics['cache_misses']) > 0
                else 0
            ),
            'avg_processing_time': self.performance_metrics['avg_processing_time'],
            'total_processing_time': self.performance_metrics['total_processing_time'],
            'optimization_config': self.optimization_config
        }
    
    def clear_cache(self) -> bool:
        """Clear the processing cache."""
        try:
            conn = sqlite3.connect(self.cache_db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM processing_cache')
            conn.commit()
            conn.close()
            
            # Reset cache metrics
            self.performance_metrics['cache_hits'] = 0
            self.performance_metrics['cache_misses'] = 0
            
            logger.info("Cache cleared successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to clear cache: {str(e)}")
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        try:
            conn = sqlite3.connect(self.cache_db_path)
            cursor = conn.cursor()
            
            # Get cache size
            cursor.execute('SELECT COUNT(*) FROM processing_cache')
            cache_size = cursor.fetchone()[0]
            
            # Get cache size in bytes
            cursor.execute('SELECT SUM(LENGTH(result)) FROM processing_cache')
            cache_bytes = cursor.fetchone()[0] or 0
            
            # Get oldest and newest entries
            cursor.execute('SELECT MIN(created_at), MAX(created_at) FROM processing_cache')
            oldest, newest = cursor.fetchone()
            
            conn.close()
            
            return {
                'cache_size': cache_size,
                'cache_bytes': cache_bytes,
                'oldest_entry': oldest,
                'newest_entry': newest,
                'cache_ttl_hours': self.cache_ttl.total_seconds() / 3600
            }
            
        except Exception as e:
            logger.error(f"Failed to get cache stats: {str(e)}")
            return {}
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get system status with optimization information."""
        base_status = await self.base_orchestrator.get_system_status()
        
        return {
            **base_status,
            'optimization_enabled': True,
            'performance_metrics': self.get_performance_metrics(),
            'cache_stats': self.get_cache_stats(),
            'optimization_config': self.optimization_config
        } 
"""
Configuration settings for the OCR Receipt Processing Agent Swarm
"""

import os
from typing import Dict, Any

# Database Configuration
DATABASE_CONFIG = {
    'path': os.getenv('DB_PATH', 'receipts.db'),
    'backup_enabled': os.getenv('DB_BACKUP_ENABLED', 'true').lower() == 'true',
    'backup_interval_hours': int(os.getenv('DB_BACKUP_INTERVAL', '24'))
}

# File Storage Configuration
STORAGE_CONFIG = {
    'uploads_dir': os.getenv('UPLOADS_DIR', 'uploads'),
    'reports_dir': os.getenv('REPORTS_DIR', 'reports'),
    'max_file_size_mb': int(os.getenv('MAX_FILE_SIZE_MB', '50')),
    'allowed_extensions': ['.pdf'],
    'cleanup_old_files_days': int(os.getenv('CLEANUP_DAYS', '30'))
}

# OCR Configuration
OCR_CONFIG = {
    'tesseract_path': os.getenv('TESSERACT_PATH', None),
    'confidence_threshold': float(os.getenv('OCR_CONFIDENCE_THRESHOLD', '0.6')),
    'preprocessing_enabled': os.getenv('OCR_PREPROCESSING', 'true').lower() == 'true',
    'language': os.getenv('OCR_LANGUAGE', 'eng')
}

# Agent Configuration
AGENT_CONFIG = {
    'scan_agent': {
        'enabled': True,
        'timeout_seconds': int(os.getenv('SCAN_TIMEOUT', '60')),
        'max_retries': int(os.getenv('SCAN_MAX_RETRIES', '3'))
    },
    'analyze_agent': {
        'enabled': True,
        'timeout_seconds': int(os.getenv('ANALYZE_TIMEOUT', '30')),
        'extraction_quality_threshold': float(os.getenv('EXTRACTION_QUALITY_THRESHOLD', '0.5'))
    },
    'verify_agent': {
        'enabled': True,
        'timeout_seconds': int(os.getenv('VERIFY_TIMEOUT', '30')),
        'verification_score_threshold': float(os.getenv('VERIFICATION_SCORE_THRESHOLD', '0.7'))
    },
    'reporting_agent': {
        'enabled': True,
        'timeout_seconds': int(os.getenv('REPORTING_TIMEOUT', '60')),
        'generate_visualizations': os.getenv('GENERATE_VISUALIZATIONS', 'true').lower() == 'true'
    }
}

# Strands Configuration
STRANDS_CONFIG = {
    'enabled': os.getenv('USE_STRANDS', 'true').lower() == 'true',
    'fallback_enabled': os.getenv('STRANDS_FALLBACK', 'true').lower() == 'true',
    'max_concurrent_strands': int(os.getenv('MAX_CONCURRENT_STRANDS', '10')),
    'strand_timeout_seconds': int(os.getenv('STRAND_TIMEOUT', '300'))
}

# Web Server Configuration
WEB_CONFIG = {
    'host': os.getenv('WEB_HOST', '0.0.0.0'),
    'port': int(os.getenv('WEB_PORT', '8000')),
    'debug': os.getenv('DEBUG', 'false').lower() == 'true',
    'cors_enabled': os.getenv('CORS_ENABLED', 'true').lower() == 'true',
    'rate_limit_enabled': os.getenv('RATE_LIMIT_ENABLED', 'true').lower() == 'true',
    'max_requests_per_minute': int(os.getenv('MAX_REQUESTS_PER_MINUTE', '100'))
}

# Logging Configuration
LOGGING_CONFIG = {
    'level': os.getenv('LOG_LEVEL', 'INFO'),
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file_enabled': os.getenv('LOG_TO_FILE', 'true').lower() == 'true',
    'log_file': os.getenv('LOG_FILE', 'receipt_processing.log'),
    'max_log_size_mb': int(os.getenv('MAX_LOG_SIZE_MB', '10')),
    'backup_count': int(os.getenv('LOG_BACKUP_COUNT', '5'))
}

# Processing Configuration
PROCESSING_CONFIG = {
    'max_concurrent_jobs': int(os.getenv('MAX_CONCURRENT_JOBS', '5')),
    'job_timeout_seconds': int(os.getenv('JOB_TIMEOUT', '600')),
    'batch_size': int(os.getenv('BATCH_SIZE', '10')),
    'retry_failed_jobs': os.getenv('RETRY_FAILED_JOBS', 'true').lower() == 'true',
    'max_retry_attempts': int(os.getenv('MAX_RETRY_ATTEMPTS', '3'))
}

# Validation Configuration
VALIDATION_CONFIG = {
    'date_validation': {
        'enabled': True,
        'max_future_days': int(os.getenv('MAX_FUTURE_DAYS', '0')),
        'max_past_years': int(os.getenv('MAX_PAST_YEARS', '5'))
    },
    'amount_validation': {
        'enabled': True,
        'min_amount': float(os.getenv('MIN_AMOUNT', '0.01')),
        'max_amount': float(os.getenv('MAX_AMOUNT', '10000.00')),
        'tax_percentage_max': float(os.getenv('MAX_TAX_PERCENTAGE', '15.0'))
    },
    'vendor_validation': {
        'enabled': True,
        'min_name_length': int(os.getenv('MIN_VENDOR_NAME_LENGTH', '2')),
        'max_name_length': int(os.getenv('MAX_VENDOR_NAME_LENGTH', '100'))
    }
}

# Report Configuration
REPORT_CONFIG = {
    'summary_report': {
        'enabled': True,
        'include_charts': True,
        'include_recommendations': True
    },
    'detailed_analysis': {
        'enabled': True,
        'include_spending_patterns': True,
        'include_vendor_analysis': True,
        'include_category_analysis': True,
        'include_temporal_analysis': True,
        'include_quality_metrics': True
    },
    'visualizations': {
        'enabled': True,
        'chart_types': ['pie', 'bar', 'line'],
        'max_data_points': int(os.getenv('MAX_CHART_DATA_POINTS', '50'))
    },
    'export_formats': ['json', 'csv', 'pdf']
}

# Security Configuration
SECURITY_CONFIG = {
    'api_key_required': os.getenv('API_KEY_REQUIRED', 'false').lower() == 'true',
    'api_key_header': os.getenv('API_KEY_HEADER', 'X-API-Key'),
    'allowed_origins': os.getenv('ALLOWED_ORIGINS', '*').split(','),
    'file_upload_validation': True,
    'sql_injection_protection': True
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    'enable_caching': os.getenv('ENABLE_CACHING', 'true').lower() == 'true',
    'cache_ttl_seconds': int(os.getenv('CACHE_TTL', '3600')),
    'enable_compression': os.getenv('ENABLE_COMPRESSION', 'true').lower() == 'true',
    'max_memory_usage_mb': int(os.getenv('MAX_MEMORY_USAGE_MB', '512')),
    'enable_monitoring': os.getenv('ENABLE_MONITORING', 'true').lower() == 'true'
}

def get_config() -> Dict[str, Any]:
    """Get complete configuration dictionary."""
    return {
        'database': DATABASE_CONFIG,
        'storage': STORAGE_CONFIG,
        'ocr': OCR_CONFIG,
        'agents': AGENT_CONFIG,
        'strands': STRANDS_CONFIG,
        'web': WEB_CONFIG,
        'logging': LOGGING_CONFIG,
        'processing': PROCESSING_CONFIG,
        'validation': VALIDATION_CONFIG,
        'reports': REPORT_CONFIG,
        'security': SECURITY_CONFIG,
        'performance': PERFORMANCE_CONFIG
    }

def validate_config() -> bool:
    """Validate configuration settings."""
    try:
        config = get_config()
        
        # Validate required directories
        for dir_path in [config['storage']['uploads_dir'], config['storage']['reports_dir']]:
            if not os.path.exists(dir_path):
                os.makedirs(dir_path)
        
        # Validate numeric ranges
        if not (0 <= config['ocr']['confidence_threshold'] <= 1):
            raise ValueError("OCR confidence threshold must be between 0 and 1")
        
        if config['processing']['max_concurrent_jobs'] <= 0:
            raise ValueError("Max concurrent jobs must be positive")
        
        if config['web']['port'] <= 0 or config['web']['port'] > 65535:
            raise ValueError("Web port must be between 1 and 65535")
        
        return True
        
    except Exception as e:
        print(f"Configuration validation failed: {str(e)}")
        return False

def print_config():
    """Print current configuration for debugging."""
    config = get_config()
    print("Current Configuration:")
    print("=" * 50)
    
    for section, settings in config.items():
        print(f"\n[{section.upper()}]")
        for key, value in settings.items():
            if isinstance(value, dict):
                print(f"  {key}:")
                for sub_key, sub_value in value.items():
                    print(f"    {sub_key}: {sub_value}")
            else:
                print(f"  {key}: {value}")

if __name__ == "__main__":
    print_config() 
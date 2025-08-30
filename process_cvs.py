#!/usr/bin/env python3
"""
CV Processing Pipeline
Scans data/pdfs/ directory, processes PDF files, and stores results in SQLite database.
"""
import os
import sys
from pathlib import Path
from datetime import datetime
import logging
import json
from typing import List, Dict, Any, Tuple
import hashlib

# Add src to path
sys.path.append('src')

from database import init_database, upsert_candidate, get_candidate, get_all_candidates
from cv_parser import parse_complete_cv, extract_text_from_pdf
from matcher import calculate_match_score

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('cv_processing.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Processing configuration
PDF_DIRECTORY = Path("data/pdfs")
PROCESSED_FILES_LOG = "data/processed_files.json"


class CVProcessingPipeline:
    """Main CV processing pipeline class."""
    
    def __init__(self):
        self.stats = {
            'total_files': 0,
            'processed': 0,
            'skipped': 0,
            'errors': 0,
            'new_candidates': 0,
            'updated_candidates': 0,
            'validation_failures': 0
        }
        self.processing_details = []
        self.processed_files_log = self.load_processed_files_log()
    
    def load_processed_files_log(self) -> Dict[str, Any]:
        """Load log of previously processed files."""
        try:
            if Path(PROCESSED_FILES_LOG).exists():
                with open(PROCESSED_FILES_LOG, 'r') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.warning(f"Could not load processed files log: {e}")
            return {}
    
    def save_processed_files_log(self):
        """Save log of processed files."""
        try:
            os.makedirs(os.path.dirname(PROCESSED_FILES_LOG), exist_ok=True)
            with open(PROCESSED_FILES_LOG, 'w') as f:
                json.dump(self.processed_files_log, f, indent=2)
        except Exception as e:
            logger.error(f"Could not save processed files log: {e}")
    
    def get_file_hash(self, file_path: Path) -> str:
        """Calculate file hash for change detection."""
        try:
            hasher = hashlib.md5()
            with open(file_path, 'rb') as f:
                # Read in chunks to handle large files
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception as e:
            logger.error(f"Error calculating hash for {file_path}: {e}")
            return ""
    
    def should_process_file(self, file_path: Path, force_reprocess: bool = False) -> Tuple[bool, str]:
        """
        Determine if file should be processed based on modification date and hash.
        
        Returns:
            Tuple of (should_process, reason)
        """
        filename = file_path.name
        
        if force_reprocess:
            return True, "Force reprocess requested"
        
        if filename not in self.processed_files_log:
            return True, "New file"
        
        file_info = self.processed_files_log[filename]
        
        # Check file modification time
        current_mtime = file_path.stat().st_mtime
        stored_mtime = file_info.get('mtime', 0)
        
        if current_mtime > stored_mtime:
            return True, "File modified since last processing"
        
        # Check file hash as additional verification
        current_hash = self.get_file_hash(file_path)
        stored_hash = file_info.get('hash', '')
        
        if current_hash != stored_hash:
            return True, "File content changed"
        
        return False, "File already processed and unchanged"
    
    def validate_parsed_data(self, cv_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate quality of parsed CV data.
        
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        # Check required fields
        if not cv_data.get('name') or cv_data['name'].strip() == 'Unknown':
            issues.append("Name not found or invalid")
        
        if not cv_data.get('filename'):
            issues.append("Filename missing")
        
        # Check for reasonable data
        skills = cv_data.get('skills', [])
        if len(skills) == 0:
            issues.append("No skills extracted")
        elif len(skills) < 3:
            issues.append(f"Very few skills extracted ({len(skills)})")
        
        work_experience = cv_data.get('work_experience', [])
        if len(work_experience) == 0:
            issues.append("No work experience extracted")
        
        experience_years = cv_data.get('experience_years', 0)
        if experience_years == 0 and len(work_experience) > 0:
            issues.append("Work experience found but years not calculated")
        
        # Check for contact information
        contact_fields = ['email', 'phone', 'location']
        contact_count = sum(1 for field in contact_fields if cv_data.get(field))
        if contact_count == 0:
            issues.append("No contact information found")
        
        # Summary length check
        summary = cv_data.get('summary', '')
        if len(summary) < 50:
            issues.append("Summary very short or missing")
        
        # Determine if data is valid (critical issues)
        critical_issues = [
            "Name not found or invalid",
            "Filename missing"
        ]
        
        has_critical_issues = any(issue in issues for issue in critical_issues)
        is_valid = not has_critical_issues
        
        return is_valid, issues
    
    def process_single_pdf(self, pdf_path: Path, force_reprocess: bool = False) -> Dict[str, Any]:
        """
        Process a single PDF file.
        
        Returns:
            Dictionary with processing results
        """
        filename = pdf_path.name
        result = {
            'filename': filename,
            'status': 'unknown',
            'message': '',
            'candidate_id': None,
            'validation_issues': [],
            'processing_time': 0,
            'file_size': 0
        }
        
        start_time = datetime.now()
        
        try:
            result['file_size'] = pdf_path.stat().st_size
            
            # Check if we should process this file
            should_process, reason = self.should_process_file(pdf_path, force_reprocess)
            
            if not should_process:
                result['status'] = 'skipped'
                result['message'] = reason
                self.stats['skipped'] += 1
                return result
            
            logger.info(f"Processing {filename} - {reason}")
            
            # Parse the CV
            try:
                cv_data = parse_complete_cv(str(pdf_path))
            except Exception as parse_error:
                logger.error(f"Error parsing {filename}: {parse_error}")
                result['status'] = 'parse_error'
                result['message'] = f"Parse error: {str(parse_error)}"
                self.stats['errors'] += 1
                return result
            
            # Validate parsed data
            is_valid, validation_issues = self.validate_parsed_data(cv_data)
            result['validation_issues'] = validation_issues
            
            if not is_valid:
                logger.warning(f"Data validation failed for {filename}: {validation_issues}")
                result['status'] = 'validation_failed'
                result['message'] = f"Validation failed: {'; '.join(validation_issues)}"
                self.stats['validation_failures'] += 1
                return result
            
            if validation_issues:
                logger.info(f"Data quality issues for {filename}: {validation_issues}")
            
            # Check if candidate already exists
            existing_candidates = {c['filename']: c for c in get_all_candidates()}
            is_update = filename in existing_candidates
            
            # Store in database
            try:
                candidate_id = upsert_candidate(cv_data)
                result['candidate_id'] = candidate_id
                
                if is_update:
                    result['status'] = 'updated'
                    result['message'] = f"Updated existing candidate (ID: {candidate_id})"
                    self.stats['updated_candidates'] += 1
                else:
                    result['status'] = 'new'
                    result['message'] = f"Created new candidate (ID: {candidate_id})"
                    self.stats['new_candidates'] += 1
                
                self.stats['processed'] += 1
                
                # Update processed files log
                self.processed_files_log[filename] = {
                    'mtime': pdf_path.stat().st_mtime,
                    'hash': self.get_file_hash(pdf_path),
                    'processed_at': datetime.now().isoformat(),
                    'candidate_id': candidate_id,
                    'status': result['status']
                }
                
            except Exception as db_error:
                logger.error(f"Database error for {filename}: {db_error}")
                result['status'] = 'database_error'
                result['message'] = f"Database error: {str(db_error)}"
                self.stats['errors'] += 1
                return result
            
        except Exception as e:
            logger.error(f"Unexpected error processing {filename}: {e}")
            result['status'] = 'error'
            result['message'] = f"Unexpected error: {str(e)}"
            self.stats['errors'] += 1
        
        finally:
            end_time = datetime.now()
            result['processing_time'] = (end_time - start_time).total_seconds()
        
        return result
    
    def get_pdf_files(self, limit: int = None) -> List[Path]:
        """Get list of PDF files to process."""
        if not PDF_DIRECTORY.exists():
            logger.error(f"PDF directory {PDF_DIRECTORY} does not exist")
            return []
        
        pdf_files = list(PDF_DIRECTORY.glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {PDF_DIRECTORY}")
            return []
        
        # Sort by modification time (newest first)
        pdf_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        if limit:
            pdf_files = pdf_files[:limit]
        
        logger.info(f"Found {len(pdf_files)} PDF files to process")
        return pdf_files
    
    def process_all_pdfs(self, limit: int = None, force_reprocess: bool = False) -> Dict[str, Any]:
        """
        Process all PDF files in the directory.
        
        Args:
            limit: Maximum number of files to process (None for all)
            force_reprocess: Force reprocessing of all files
            
        Returns:
            Dictionary with processing results
        """
        logger.info("Starting CV processing pipeline")
        start_time = datetime.now()
        
        # Initialize database
        try:
            init_database()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            return {'error': f"Database initialization failed: {e}"}
        
        # Get PDF files
        pdf_files = self.get_pdf_files(limit)
        if not pdf_files:
            return {
                'success': False,
                'message': 'No PDF files found to process',
                'stats': self.stats
            }
        
        self.stats['total_files'] = len(pdf_files)
        
        # Process each file
        for pdf_file in pdf_files:
            try:
                result = self.process_single_pdf(pdf_file, force_reprocess)
                self.processing_details.append(result)
                
                # Log progress
                processed_count = self.stats['processed'] + self.stats['skipped'] + self.stats['errors'] + self.stats['validation_failures']
                logger.info(f"Progress: {processed_count}/{len(pdf_files)} files processed")
                
            except KeyboardInterrupt:
                logger.info("Processing interrupted by user")
                break
            except Exception as e:
                logger.error(f"Error processing {pdf_file.name}: {e}")
                self.stats['errors'] += 1
        
        # Save processed files log
        self.save_processed_files_log()
        
        end_time = datetime.now()
        total_time = (end_time - start_time).total_seconds()
        
        # Generate summary
        summary = {
            'success': True,
            'processing_time': total_time,
            'stats': self.stats,
            'processing_details': self.processing_details,
            'summary_message': self.generate_summary_message()
        }
        
        logger.info(f"Processing completed in {total_time:.2f} seconds")
        logger.info(summary['summary_message'])
        
        return summary
    
    def generate_summary_message(self) -> str:
        """Generate human-readable summary message."""
        return (
            f"Processed {self.stats['total_files']} PDF files: "
            f"{self.stats['new_candidates']} new candidates, "
            f"{self.stats['updated_candidates']} updates, "
            f"{self.stats['skipped']} skipped (unchanged), "
            f"{self.stats['validation_failures']} validation failures, "
            f"{self.stats['errors']} errors"
        )
    
    def print_detailed_report(self):
        """Print detailed processing report."""
        print("\n" + "="*80)
        print("CV PROCESSING PIPELINE REPORT")
        print("="*80)
        
        print(f"\nOVERALL STATISTICS:")
        print(f"  Total files found: {self.stats['total_files']}")
        print(f"  Successfully processed: {self.stats['processed']}")
        print(f"  New candidates: {self.stats['new_candidates']}")
        print(f"  Updated candidates: {self.stats['updated_candidates']}")
        print(f"  Skipped (unchanged): {self.stats['skipped']}")
        print(f"  Validation failures: {self.stats['validation_failures']}")
        print(f"  Errors: {self.stats['errors']}")
        
        if self.processing_details:
            print(f"\nDETAILED RESULTS:")
            print("-" * 80)
            
            for detail in self.processing_details:
                status_icon = {
                    'new': '✅',
                    'updated': '🔄',
                    'skipped': '⏭️ ',
                    'validation_failed': '⚠️ ',
                    'parse_error': '❌',
                    'database_error': '💾❌',
                    'error': '❌'
                }.get(detail['status'], '❓')
                
                print(f"{status_icon} {detail['filename']:<30} {detail['status'].upper():<15} {detail['message']}")
                
                if detail['validation_issues']:
                    for issue in detail['validation_issues']:
                        print(f"    ⚠️  {issue}")
                
                if detail['processing_time'] > 0:
                    print(f"    ⏱️  Processing time: {detail['processing_time']:.2f}s")
        
        # Show candidates with issues
        issues_found = [d for d in self.processing_details if d['validation_issues']]
        if issues_found:
            print(f"\nDATA QUALITY ISSUES FOUND:")
            print("-" * 80)
            for detail in issues_found:
                print(f"📋 {detail['filename']}:")
                for issue in detail['validation_issues']:
                    print(f"    • {issue}")
        
        print("\n" + "="*80)


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='CV Processing Pipeline')
    parser.add_argument('--limit', type=int, help='Limit number of files to process')
    parser.add_argument('--force', action='store_true', help='Force reprocess all files')
    parser.add_argument('--test', action='store_true', help='Test mode - process only 2-3 files')
    
    args = parser.parse_args()
    
    # Create pipeline
    pipeline = CVProcessingPipeline()
    
    # Determine processing limit
    if args.test:
        limit = 3
        print("🧪 TEST MODE: Processing only 2-3 files")
    else:
        limit = args.limit
    
    try:
        # Process PDFs
        results = pipeline.process_all_pdfs(limit=limit, force_reprocess=args.force)
        
        if not results.get('success'):
            print(f"❌ Processing failed: {results.get('message', 'Unknown error')}")
            return 1
        
        # Print detailed report
        pipeline.print_detailed_report()
        
        return 0
        
    except KeyboardInterrupt:
        print("\n⏹️  Processing interrupted by user")
        pipeline.print_detailed_report()
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
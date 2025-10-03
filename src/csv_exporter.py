"""
CSV export module for saving invoice data.
"""
import os
import pandas as pd
from datetime import datetime
from src.config import Config
from src.logger import setup_logger

class CSVExporter:
    """Handles exporting invoice data to CSV format."""
    
    def __init__(self):
        self.logger = setup_logger()
        
        # Ensure output directory exists
        os.makedirs(Config.OUTPUT_DIR, exist_ok=True)
    
    def export_invoices(self, invoices_data):
        """Export invoice data to CSV file."""
        try:
            if not invoices_data:
                self.logger.warning("No invoice data to export")
                return None
            
            self.logger.info(f"Exporting {len(invoices_data)} invoices to CSV...")
            
            # Create DataFrame
            df = pd.DataFrame(invoices_data)
            
            # Ensure all required columns are present
            for column in Config.CSV_COLUMNS:
                if column not in df.columns:
                    df[column] = ''
            
            # Reorder columns to match requirements
            df = df[Config.CSV_COLUMNS]
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{Config.CSV_FILENAME_PREFIX}_{timestamp}.csv"
            filepath = os.path.join(Config.OUTPUT_DIR, filename)
            
            # Export to CSV
            df.to_csv(filepath, index=False)
            
            self.logger.info(f"Successfully exported invoices to: {filepath}")
            self._log_export_summary(df, filepath)
            
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {str(e)}")
            return None
    
    def _log_export_summary(self, df, filepath):
        """Log summary of exported data."""
        try:
            total_invoices = len(df)
            paid_count = len(df[df['status'] == 'Paid'])
            partially_paid_count = len(df[df['status'] == 'Partially Paid'])
            
            self.logger.info("=== Export Summary ===")
            self.logger.info(f"File: {filepath}")
            self.logger.info(f"Total invoices: {total_invoices}")
            self.logger.info(f"Paid invoices: {paid_count}")
            self.logger.info(f"Partially paid invoices: {partially_paid_count}")
            
            if total_invoices > 0:
                total_amount = 0
                for amount_str in df['amount']:
                    try:
                        # Clean amount string and convert to float
                        clean_amount = str(amount_str).replace(',', '').replace('$', '')
                        total_amount += float(clean_amount)
                    except:
                        continue
                
                self.logger.info(f"Total amount: ${total_amount:,.2f}")
            
            self.logger.info("======================")
            
        except Exception as e:
            self.logger.warning(f"Error generating export summary: {str(e)}")
    
    def validate_csv_structure(self, filepath):
        """Validate that the exported CSV has the correct structure."""
        try:
            if not os.path.exists(filepath):
                self.logger.error(f"CSV file not found: {filepath}")
                return False
            
            # Read the CSV
            df = pd.read_csv(filepath)
            
            # Check columns
            missing_columns = [col for col in Config.CSV_COLUMNS if col not in df.columns]
            if missing_columns:
                self.logger.error(f"Missing columns in CSV: {missing_columns}")
                return False
            
            # Check for data
            if len(df) == 0:
                self.logger.warning("CSV file is empty")
                return False
            
            self.logger.info("CSV structure validation passed")
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating CSV structure: {str(e)}")
            return False
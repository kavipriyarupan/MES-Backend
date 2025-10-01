import os
import datetime
import pandas as pd
from django.core.management.base import BaseCommand
from django.utils.timezone import now, make_aware
from Dataextraction.models import PLCData, HistoricalData
from django.conf import settings

class Command(BaseCommand):
    help = "Backup and delete PLC and Historical Data older than 6 months"

    def handle(self, *args, **kwargs):
        self.stdout.write("🔄 Starting the backup and deletion process for PLC and Historical Data...")

        try:
            # Define the cutoff date (data older than 6 months will be deleted)
            cutoff_date = now() - datetime.timedelta(days=180)  # 6 months

            # Ensure cutoff_date is timezone-aware
            if cutoff_date.tzinfo is None:
                cutoff_date = make_aware(cutoff_date)

            # Backup and delete Live PLC Data
            self.backup_and_cleanup(PLCData, "PLCData", cutoff_date, "timestamp")

            # Backup and delete Historical Data
            self.backup_and_cleanup(HistoricalData, "HistoricalData", cutoff_date, "start_timestamp")

            self.stdout.write("✅ Data cleanup process completed successfully.")

        except Exception as e:
            self.stderr.write(f"❌ Error: {str(e)}")

    def backup_and_cleanup(self, model, model_name, cutoff_date, timestamp_field):
        """
        Function to backup old data to an Excel file before deleting it.
        """
        try:
            self.stdout.write(f"🔍 Checking for old {model_name} records older than 6 months...")

            # Filter records older than cutoff_date
            filter_kwargs = {f"{timestamp_field}__lte": cutoff_date}
            old_data = model.objects.filter(**filter_kwargs)

            if old_data.exists():
                count = old_data.count()
                self.stdout.write(f"⚠ Found {count} old records in {model_name}. Backing up before deletion...")

                # Convert data to DataFrame for backup
                df = pd.DataFrame(list(old_data.values()))
                
                if not df.empty:
                    # Define backup folder and file path
                    backup_folder = os.path.join(settings.BASE_DIR, "data_backups")
                    os.makedirs(backup_folder, exist_ok=True)  # Ensure directory exists

                    backup_filename = f"{model_name}_backup_{now().strftime('%Y-%m-%d')}.xlsx"
                    backup_filepath = os.path.join(backup_folder, backup_filename)

                    # Save to Excel file
                    df.to_excel(backup_filepath, index=False)
                    self.stdout.write(f"✅ Backup saved: {backup_filepath}")

                    # Now, delete the old records
                    old_data.delete()
                    self.stdout.write(f"✅ Successfully deleted {count} old records from {model_name}.")
                else:
                    self.stdout.write(f"✅ No old data found in {model_name}. No backup needed.")

            else:
                self.stdout.write(f"✅ No old data found in {model_name}. Nothing to delete.")

        except Exception as e:
            self.stderr.write(f"❌ Error while processing {model_name}: {str(e)}")

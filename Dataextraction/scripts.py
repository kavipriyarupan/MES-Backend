import snap7
from snap7.util import get_bool, get_real
import pandas as pd
import time
import os
import sys
import django
import re
import struct
import logging
from django.db import connections, connection
from datetime import datetime
import logging
import traceback
 
logging.basicConfig(filename="crash_log.txt", level=logging.DEBUG, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# ✅ Correct Django Setup
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "PLC.settings")  # Replace with your Django project name
django.setup()  # Ensures Django is fully initialized

from Dataextraction.models import PLCData

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

print("✅ Script Started...")

class PLCDataExtractor:
    """Handles PLC connection and data extraction with error handling."""

    def __init__(self, ip, rack=0, slot=1, file_path=""):
        """Initialize PLC client and connect."""
        self.ip = ip
        self.rack = rack
        self.slot = slot
        self.file_path = file_path
        self.plc = snap7.client.Client()
        self.connect_to_plc()
        self.connect_to_mysql()

    def connect_to_plc(self):
        """Establish connection to Siemens PLC with auto-reconnect."""
        try:
            self.plc.connect(self.ip, self.rack, self.slot)
            if self.plc.get_connected():
                print(f"✅ Connected to PLC: {self.ip}")
            else:
                print(f"❌ Failed to connect to PLC: {self.ip}")
                exit()
        except Exception as e:
            print(f"⚠️ Connection Error: {e}")
            self.retry_connection()

    def connect_to_mysql(self):
        """Connects to MySQL using Django ORM."""
        print("🔄 Connecting to MySQL (Django ORM)...")

        try:
            db_conn = connections["default"]
            db_conn.ensure_connection()
            if db_conn.is_usable():
                print("✅ Connected to MySQL using Django ORM!")
            else:
                raise Exception("Database connection is not usable.")
        except Exception as e:
            print(f"❌ MySQL Connection Error: {e}")
            exit()

    def retry_connection(self):
        """Retry connection in case of failure."""
        for attempt in range(5):
            time.sleep(2)
            try:
                self.plc.connect(self.ip, self.rack, self.slot)
                if self.plc.get_connected():
                    print(f"✅ Reconnected to PLC: {self.ip}")
                    return
            except Exception as e:
                print(f"⚠️ Retry {attempt+1}/5 failed: {e}")
        print("❌ Could not reconnect. Exiting...")
        exit()

    def read_float(self, db_number, start_address):
        try:
            data = self.plc.db_read(db_number, start_address, 4)
            return get_real(data, 0)
        except Exception as e:
            print(f"⚠️ Error reading float from DB{db_number} at {start_address}: {e}")
            return None

    def read_bool(self, db_number, byte_address, bit_position):
        try:
            data = self.plc.db_read(db_number, byte_address, 1)
            return get_bool(data, 0, bit_position)
        except Exception as e:
            print(f"⚠️ Error reading bool from DB{db_number} at {byte_address}.{bit_position}: {e}")
            return None

    def read_dint(self, db_number, start_address):
        try:
            data = self.plc.db_read(db_number, start_address, 4)
            return struct.unpack(">i", data)[0]  # Read 32-bit signed int
        except Exception as e:
            print(f"⚠️ Error reading DINT from DB{db_number} at {start_address}: {e}")
            return None

    def read_int(self, db_number, start_address):
        try:
            data = self.plc.db_read(db_number, start_address, 2)
            return struct.unpack(">h", data)[0]  # Read 16-bit signed int
        except Exception as e:
            print(f"⚠️ Error reading INT from DB{db_number} at {start_address}: {e}")
            return None

    def parse_address(self, address_str):
        address_str = address_str.strip()
        bool_match = re.match(r"DB(\d+)\.DBX(\d+)\.(\d+)", address_str)
        if bool_match:
            return "bool", *map(int, bool_match.groups())
        real_match = re.match(r"DB(\d+),REAL(\d+)", address_str)
        if real_match:
            return "real", *map(int, real_match.groups()), None
        dint_match = re.match(r"DB(\d+),DINT(\d+)", address_str)
        if dint_match:
            return "dint", *map(int, dint_match.groups()), None
        int_match = re.match(r"DB(\d+),INT(\d+)", address_str)
        if int_match:
            return "int", *map(int, int_match.groups()), None
        return None, None, None, None

    def read_data_dynamically(self):
        if not os.path.exists(self.file_path):
            print(f"❌ CSV file not found: {self.file_path}")
            return

        try:
            df = pd.read_csv(self.file_path)
            print("✅ CSV Loaded Successfully.")
        except Exception as e:
            print(f"⚠️ Error reading CSV file: {e}")
            return

        print("🔄 Reading Live Data Continuously:")

        while True:  # ✅ Infinite loop for live data collection
            first_timestamp = datetime.now().replace(microsecond=0)

            for _, row in df.iterrows():
                tag_name = row["Tag Name"]
                address_str = str(row["Address"]).strip()
                value = None

                try:
                    addr_type, db_number, param1, param2 = self.parse_address(address_str)
                    if addr_type == "bool":
                        value = self.read_bool(db_number, param1, param2)
                    elif addr_type == "real":
                        value = self.read_float(db_number, param1)
                    elif addr_type == "dint":
                        value = self.read_dint(db_number, param1)
                    elif addr_type == "int":
                        value = self.read_int(db_number, param1)
                    else:
                        print(f"⚠️ Unknown address format: {address_str}")

                    # ✅ MySQL Data Insertion & Update Logic
                    with connection.cursor() as cursor:
                        cursor.execute(
                            "SELECT id FROM plc_live_data_2 WHERE timestamp = %s LIMIT 1",
                            [first_timestamp],
                        )
                        existing_row = cursor.fetchone()

                    if existing_row:
                        with connection.cursor() as cursor:
                            cursor.execute(
                                f"UPDATE plc_live_data_2 SET `{tag_name}` = %s WHERE timestamp = %s",
                                [value, first_timestamp],
                            )
                        # print(f"🔄 Updated {tag_name} | Value: {value} (Type: {type(value)})")
                    else:
                        with connection.cursor() as cursor:
                            cursor.execute(
                                f"INSERT INTO plc_live_data_2 (timestamp, `{tag_name}`) VALUES (%s, %s)",
                                [first_timestamp, value],
                            )
                        # print(f"💾 Created New Row & Stored {tag_name} | Value: {value} (Type: {type(value)})")

                except Exception as e:
                    print(f"⚠️ Error processing {tag_name}: {e}")

            time.sleep(2)  # ✅ Adjust the delay as needed (1 second for live updates)

def main():
    max_retries = 5
    retry_delay = 10  # seconds

    for attempt in range(max_retries):
        try:
            # ✅ Replace with your PLC IP & CSV File Path
            plc_extractor = PLCDataExtractor(ip="192.168.0.2", rack=0, slot=1, file_path="D:\\python\\PLC\\Dataextraction\\media\\csv_upload\\ET200S1.csv")
            plc_extractor.read_data_dynamically()
        except Exception as e:
            logger.error(f"Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                logger.error("Max retries reached. Exiting...")
                raise
    

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.critical(f"🔥 Fatal Error: {e}")
        logger.critical(traceback.format_exc())
        sys.exit(1)
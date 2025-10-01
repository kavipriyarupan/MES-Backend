# import snap7.server as s7server
# from snap7.types import Areas
# import time

# def create_mock_plc():
#     server = s7server.Server()  # Create Snap7 server instance
#     db1_data = bytearray(256)  # Simulate a 256-byte data block
#     server.register_area(Areas.DB, 1, db1_data)  # Register DB1

#     # Set some initial values in DB1
#     db1_data[0] = 1  # Simulate BOOL (True at offset 0)
#     db1_data[2:6] = (12345).to_bytes(4, byteorder='big')  # Simulate DINT at offset 2

#     print("Simulated Siemens PLC is running...")
#     server.start()

#     try:
#         while True:
#             time.sleep(1)  # Keep the server running
#     except KeyboardInterrupt:
#         print("Stopping simulated PLC...")
#         server.stop()
#         server.destroy()

# if __name__ == "__main__":
#     create_mock_plc()

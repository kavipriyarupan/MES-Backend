import time


consecutive_failures = 0
heartbeat_pattern = "010101" 

def get_plc_heartbeat():
  
    return "010101" 

def validate_heartbeat(heartbeat):
    
    if heartbeat != heartbeat_pattern:
        raise RuntimeError("Heartbeat does not match expected pattern.")

def handle_heartbeat_failure():
    
    global consecutive_failures
    if consecutive_failures >= 3:
        print("Error: Maximum consecutive heartbeat mismatches reached.")
       
        consecutive_failures = 0
        print("Performing recovery action... (e.g., resetting PLC connection)")

def monitor_heartbeat():
    global consecutive_failures  
    
    while True:
        
        received_heartbeat = get_plc_heartbeat()
         
        try:
            
            validate_heartbeat(received_heartbeat)
            print("Heartbeat is valid.")
            consecutive_failures = 0  
        except RuntimeError:
        
            consecutive_failures += 1
            print(f"Consecutive Failures: {consecutive_failures}")
            
            
            handle_heartbeat_failure()
        
        time.sleep(5) 

monitor_heartbeat()


    
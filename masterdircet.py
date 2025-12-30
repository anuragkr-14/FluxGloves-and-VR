import serial
import pydirectinput  # Must work with games
import time
import threading
import sys

# ========================================================
#   CONFIGURATION
# ========================================================
PORT_MOVEMENT = 'COM3'  
PORT_ACTIONS  = 'COM5'  
BAUD_RATE     = 9600
    
# --- DEBUG SETTING ---
DEBUG_MODE = True

# GAME SETTINGS
MOUSE_SENSITIVITY = 15 
pydirectinput.FAILSAFE = True 
pydirectinput.PAUSE = 0.0

is_shooting = False 
# NEW: Tracks the state of the Index Finger to ensure a single click, not continuous fire.
last_index_state = '0' 

print("================================================")
print("      VR DIRECT-INPUT CONTROLLER (DEBUG)        ")
print("================================================")

def listen_to_board(port_name, board_type):
    global is_shooting
    # Reference the new global state variable
    global last_index_state 
    
    try:
        print(f"[{board_type}] Connecting to {port_name}...")
        ser = serial.Serial(port_name, BAUD_RATE, timeout=1)
        time.sleep(2)
        print(f"[{board_type}] SUCCESS: Connected!")
        
        while True:
            if ser.in_waiting:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if not line: continue
                
                # --- DEBUG PRINTING ---
                if DEBUG_MODE:
                    print(f"[{board_type}]: {line}") 

                # ---------------------------------------------------------
                # LOGIC A: MOVEMENT (MPU) -- UNCHANGED
                # ---------------------------------------------------------
                if board_type == "MOVEMENT":
                    
                    # Mouse Look
                    if "LOOK_LEFT" in line:    
                        pydirectinput.moveRel(-MOUSE_SENSITIVITY, 0)
                    elif "LOOK_RIGHT" in line:  
                        pydirectinput.moveRel(MOUSE_SENSITIVITY, 0)
                    elif "LOOK_UP" in line:    
                        pydirectinput.moveRel(0, -MOUSE_SENSITIVITY)
                    elif "LOOK_DOWN" in line:  
                        pydirectinput.moveRel(0, MOUSE_SENSITIVITY)
                    
                    # Walking
                    elif "STEP_FWD" in line:    pydirectinput.press('w')
                    elif "STEP_BACK" in line:   pydirectinput.press('s')
                    elif "STEP_LEFT" in line:   pydirectinput.press('a')
                    elif "STEP_RIGHT" in line:  pydirectinput.press('d')
                    
                    # Running
                    elif "RUN_START_FWD" in line: pydirectinput.keyDown('w')
                    elif "RUN_STOP_FWD" in line:  pydirectinput.keyUp('w')

                # ---------------------------------------------------------
                # LOGIC B: ACTIONS (FLEX) -- MODIFIED FOR SINGLE CLICK
                # ---------------------------------------------------------
                elif board_type == "ACTIONS":
                    # Expected: "1,0,0,0,0" (First value changes)
                    parts = line.split(',')
                    
                    if len(parts) == 5:
                        # Index_status is '1' when bent, '0' when released
                        index_status = parts[0] 
                        
                        # --- MODIFIED LOGIC FOR SINGLE CLICK/ACTION ---
                        
                        # Trigger only if the status changes from '0' to '1'
                        if index_status == '1' and last_index_state == '0':
                            if DEBUG_MODE: print(">> SINGLE LEFT CLICK!")
                            
                            # Perform the single click action
                            pydirectinput.click() # Simulates mouse down and mouse up instantly
                            
                        # Update the global state tracker
                        last_index_state = index_status 

    except Exception as e:
        print(f"[{board_type}] Error: {e}")

if _name_ == "_main_":
    t1 = threading.Thread(target=listen_to_board, args=(PORT_MOVEMENT, "MOVEMENT"))
    t2 = threading.Thread(target=listen_to_board, args=(PORT_ACTIONS, "ACTIONS"))
    t1.daemon = True
    t2.daemon = True
    t1.start()
    t2.start()
    
    print("LISTENING... Press Ctrl+C to stop.")
    try: 
        while True: time.sleep(1)
    except KeyboardInterrupt:
        print("Exiting...")
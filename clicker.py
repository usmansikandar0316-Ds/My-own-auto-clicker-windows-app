import sys
import threading
import time
import tkinter as tk
from pynput import keyboard
from pynput.mouse import Button, Controller

# Initialize central mouse controller
core_mouse = Controller()
recorded_positions = []
keyboard_listener = None

def execute_rapid_clicks():
    """Triggers rapid-fire sequential clicks so the UI can update between tab closes."""
    global recorded_positions
    if not recorded_positions:
        return

    # Save original cursor position so we can return to it later
    original_pos = core_mouse.position
    
    print(f"Starting rapid-fire close on {len(recorded_positions)} tabs...")
    
    # Loop through each position sequentially with a tiny buffer time
    for pos in recorded_positions:
        core_mouse.position = pos
        time.sleep(0.02)  # Give the OS a split second to register the move
        core_mouse.click(Button.left, 1)
        time.sleep(0.05)  # Crucial buffer: allows the browser tab to close and layout to shift
        
    # Return mouse to where you had it originally
    core_mouse.position = original_pos
    print("All tabs processed.")

def update_ui_status(text):
    """Safely schedules an update to the GUI label from a background thread."""
    window.after(0, lambda: status_label.config(text=text))

def on_press(key):
    global recorded_positions
    try:
        if hasattr(key, 'char') and key.char is not None:
            key_name = key.char.lower()
            
            # 1. RECORD POSITION ('R')
            if key_name == 'r':
                current_pos = core_mouse.position
                recorded_positions.append(current_pos)
                update_ui_status(f"Recorded Positions: {len(recorded_positions)}")
                
            # 2. RAPID PLAYBACK ('P')
            elif key_name == 'p':
                # Run the execution inside its own thread so it doesn't freeze the window UI
                playback_thread = threading.Thread(target=execute_rapid_clicks)
                playback_thread.start()

            # 3. CLEAR MEMORY ('C')
            elif key_name == 'c':
                recorded_positions.clear()
                update_ui_status("Recorded Positions: 0 (Cleared)")

    except Exception:
        pass

    # Handle Exit via ESC key globally
    if key == keyboard.Key.esc:
        window.after(0, on_close)

def on_close():
    """Safely stop the keyboard listener and close the window."""
    global keyboard_listener
    if keyboard_listener:
        keyboard_listener.stop()
    window.destroy()
    sys.exit()

# --- GUI Setup ---
window = tk.Tk()
window.title("Simultaneous Multi-Clicker")
window.geometry("380x280")
window.resizable(False, False)

# Force the window to stay on top so you can always see your counter status
window.attributes('-topmost', True)

# Handle the standard window 'X' close button
window.protocol("WM_DELETE_WINDOW", on_close)

# Title Label
title_lbl = tk.Label(window, text="Mouse Clicker Automation", font=("Arial", 14, "bold"), fg="#333333")
title_lbl.pack(pady=15)

# Instructions Box Frame
instructions_frame = tk.LabelFrame(window, text=" Control Keys ", font=("Arial", 10, "bold"), padx=15, pady=10)
instructions_frame.pack(padx=20, fill="both", expand=True)

# Key Labels
tk.Label(instructions_frame, text="[ R ]  Hover & Press to RECORD a location", font=("Arial", 10), anchor="w").pack(fill="x", pady=4)
tk.Label(instructions_frame, text="[ P ]  Press to PLAYBACK all clicks at once", font=("Arial", 10), anchor="w").pack(fill="x", pady=4)
tk.Label(instructions_frame, text="[ C ]  Press to CLEAR all saved locations", font=("Arial", 10), anchor="w").pack(fill="x", pady=4)
tk.Label(instructions_frame, text="[ ESC ]  Press to EXIT the application", font=("Arial", 10), anchor="w").pack(fill="x", pady=4)

# Dynamic Counter Status Label
status_label = tk.Label(window, text="Recorded Positions: 0", font=("Arial", 11, "bold"), fg="#0066cc")
status_label.pack(pady=15)

# Close Button at the bottom
close_button = tk.Button(window, text="Close App", font=("Arial", 10), bg="#cc3333", fg="white", width=15, command=on_close)
close_button.pack(pady=10)

# Start the keyboard listener globally in the background
keyboard_listener = keyboard.Listener(on_press=on_press)
keyboard_listener.start()

# Launch the interactive window
window.mainloop()

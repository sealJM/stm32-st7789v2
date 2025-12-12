import serial
import threading
import time
import sys

PORT = "COM4"
BAUDRATE = 115200
READ_SIZE = 1024

def read_from_port():
    global ser
    while True:
        if not ser:
            # try to open
            while True:
                try:
                    ser = serial.Serial(PORT, BAUDRATE, timeout=0)
                    print(f"\n--- Reconnected to {PORT} ---")
                    break
                except serial.SerialException:
                    print(f"Waiting for {PORT} ...")
                    time.sleep(1)

        try:
            data = ser.read(READ_SIZE)
            if data:
                print(data.decode("utf-8", errors="ignore"), end="", flush=True)
        except serial.SerialException:
            print("\n--- Serial disconnected ---")
            try:
                ser.close()
            except:
                pass
            ser = None
            time.sleep(1)  # wait before retrying

def main():
    global ser
    ser = None

    # Start background reader thread
    threading.Thread(target=read_from_port, daemon=True).start()

    print("Type and press ENTER to send. Ctrl-C to exit.")

    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                continue
            # ensure CRLF for MicroPython
            if line.endswith("\n"):
                line = line[:-1] + "\r\n"

            while not ser:
                # wait until port is connected
                time.sleep(0.1)

            ser.write(line.encode("utf-8"))
            ser.flush()
        except KeyboardInterrupt:
            print("\nExiting...")
            if ser:
                try: ser.close()
                except: pass
            break
        except serial.SerialException:
            print("\n--- Write failed, waiting to reconnect ---")
            ser = None

if __name__ == "__main__":
    main()

import serial
import struct
import time

BAUD = 9600

# Program start
def start():
    print(f"========== KELLER LEX 1 - PRESSURE READER ==========\n\n")

def ask_for_port():
    while True:
        DEV_PORT = input("Enter the port address: ").strip()
        
        if DEV_PORT:
            return DEV_PORT
        print("Invalid input!")

def ask_for_addr():
    while True:
        try:
            return int(input("Enter the dev address (1 is standard): "))
        except ValueError:
            print("Invalid input!")

def f48_init_connection(PORT: str, DEV_ADDR: int):
    try:
        client = serial.Serial(
            PORT,
            BAUD,
            timeout=1,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            bytesize=serial.EIGHTBITS)
    
        payload = bytes([DEV_ADDR, 48])
        f48_msg = payload + crc16_chksum(payload)

        print(f"Initiating connection to {PORT} (F48)...")
        client.reset_input_buffer()
        client.write(f48_msg)

        time.sleep(0.5)
        f48_res = client.read(client.in_waiting or 10)

        if not f48_res:
            print("No response from device, check connection and try again!")
            return None
        else:
            print(f"Connection established (Answer: {f48_res.hex()})")
            return client
    except Exception as err:
        print(f"Error occurred: {err}")
        return None

def f73_read_pressure(client: serial.Serial, DEV_ADDR: int):
    time.sleep(0.2)

    try:
        f73_payload = bytes([DEV_ADDR, 73, 1])
        f73_msg = f73_payload + crc16_chksum(f73_payload)

        print(f"Reading pressure (F73)... ")
        client.reset_input_buffer()
        client.write(f73_msg)

        time.sleep(0.5)
        f73_resp = client.read(client.in_waiting or 9)

        if len(f73_resp) >= 8:
            print(f"Answer (F73): {f73_resp.hex()}\n\n")
            current_pressure = struct.unpack(">f", f73_resp[2:6])[0]
            return current_pressure
        else:
            print(f"Invalid answer from device: {f73_resp.hex() if f73_resp 
                                             else 'No answer from device!'}")
            return None
    except Exception as err:
        print(f"Error occurred: {err}")
        return None

def crc16_chksum(data: bytes):
    crc = 0xFFFF

    for byte in data:
        crc ^= byte

        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return bytes([(crc >> 8) & 0xFF, crc & 0xFF])
    
def close_connection(client: serial.Serial):
    if client:    
        try:
            client.close()
        except Exception as err:
            print(f"Error occurred: {err}")
            return None

def main():
    start()

    PORT = ask_for_port()
    DEV_ADDR = ask_for_addr()

    client = f48_init_connection(PORT, DEV_ADDR)

    if client:
        try:
            pressure = f73_read_pressure(client, DEV_ADDR)

            if pressure is not None:
                print(f"\nCURRENT PRESSURE: {pressure:.4f} bar")
        finally:
            close_connection(client)

if __name__ == "__main__":
    main()
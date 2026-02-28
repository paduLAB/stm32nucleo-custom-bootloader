from enum import Enum, auto
from PySide6.QtCore import QObject, Signal

from typing import List

import os
import serial
import threading
import time
from src.crc import crc16_with_preset

FIRST_APP_ADDR = 0x08010000
MAX_APPFW_SIZE = 65504

HEADER_BYTE_0 = 0xAA
HEADER_BYTE_1 = 0x55

HEADER_POS = 0
HEADER_LEN = 2
LENGTH_POS = (HEADER_POS + HEADER_LEN)
LENGTH_LEN = 2
REQ_ID_POS = (LENGTH_POS + LENGTH_LEN)
REQ_ID_LEN = 1
REQ_CMD_POS = (REQ_ID_POS + REQ_ID_LEN)
REQ_CMD_LEN = 1
PAYLOAD_POS = (REQ_CMD_POS + REQ_CMD_LEN)

CHECKSUM_LEN = 2

chunks = []

fwSize = 0
chunkMaxSize = 0

class request_id_code(Enum):
	ID_BOOTLOADER   = 0xB0
	ID_APP          = 0xA0

class request_cmd_code(Enum):
	CMD_BOOTLOADER_INFO			= 0x14
	CMD_BOOTLOADER_LAUNCH_APP	= 0xBE
	CMD_BOOTLOADER_ERASE		= 0xEA
	CMD_BOOTLOADER_INIT_UPDATE	= 0xF0
	CMD_BOOTLOADER_PROGRAM		= 0xF1
	CMD_BOOTLOADER_CHECK_APP	= 0xF2

class BootloaderState(Enum):
    IDLE = auto()
    INIT_UPDATE = auto()
    WAIT_INIT_UPDATE_ACK = auto()
    ERASE = auto()
    WAIT_ERASE_ACK = auto()
    PROGRAM = auto()
    WAIT_PROGRAM_ACK = auto()
    CHECK_APP = auto()
    WAIT_CHECK_APP_ACK = auto()
    DONE = auto()
    ERROR = auto()

def computeCRC(data):
    crc16 = crc16_with_preset(data, 'CRC-16-XMODEM')
    crc16msb = (crc16 >> 8) & 0xFF 
    crc16lsb = crc16 & 0xFF  
    return crc16msb, crc16lsb

def preparePacket(id, cmd, payload):
    if payload == None:
        packet_len = REQ_ID_LEN + REQ_CMD_LEN + CHECKSUM_LEN
    else:
        packet_len = REQ_ID_LEN + REQ_CMD_LEN + CHECKSUM_LEN + len(payload)

    packet_len_msb = (packet_len >> 8) & 0xFF  
    packet_len_lsb  = packet_len & 0xFF         

    data = bytearray()
    data.append(HEADER_BYTE_0)
    data.append(HEADER_BYTE_1)
    data.append(packet_len_msb)
    data.append(packet_len_lsb)
    data.append(id)
    data.append(cmd)

    if payload != None:
        data.extend(payload)
    
    crc_msb, crc_lsb = computeCRC(data)
    
    data.append(crc_msb)
    data.append(crc_lsb)
    
    return data

def setNewFwLen(_fwSize):
    global fwSize
    fwSize = _fwSize

def split_bytes_in_chunks(data: bytes, _chunk_size: int = 256) -> List[bytes]:
    global chunkMaxSize
    chunkMaxSize = _chunk_size
    for i in range(0, len(data), chunkMaxSize):
        chunks.append(data[i:i+chunkMaxSize])
    print(f"num chunks: {len(chunks)}")
    print(f"last packet size: {len(chunks[-1])} bytes")
    return chunks

def split_file_in_chunks(file_path: str, _chunk_size: int = 256) -> List[bytes]:
    global chunkMaxSize
    chunkMaxSize = _chunk_size
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File non trovato: {file_path}")

    with open(file_path, "rb") as file:
        while True:
            chunk = file.read(chunkMaxSize)
            if not chunk:
                break
            chunks.append(chunk)
    print(f"num chuncks: {len(chunks)}")
    print(f"last packet size:{len(chunks[len(chunks)-1])} bytes")
    return chunks


class SerialManager(QObject):
    log_signal = Signal(str)
    comm_status_signal = Signal(str)
    bl_version_signal = Signal(str)
    app_version_signal = Signal(str)
    ledStatus_signal = Signal(str)

    def __init__(self, port, baudrate):
        super().__init__()  
        self.port = port
        self.baudrate = baudrate
        self.ser = None
        self.running = False
        self.rx_buffer = bytearray()
        self.callback = None  # function to call on valid packet income
        ##Flashing Thread
        self.state = BootloaderState.IDLE
        self.current_chunk_index = 0
        self.total_chunks = 0
        self.ack_received = threading.Event()
        self.comm_retry = 0
        self.COMM_MAX_RETRY = 5
        self._comm_deadline = 0
        ##Keep Alive Thread
        self._keepAlive_timer = 0
        self._keepAlive_state = 3

    
    def close(self):
        self.running = False
        if self.is_connected():
            self.ser.close()

    def on_port_selected(self, sel_port, sel_baudrate, sel_parity):
        try:
            """SerialPortSelector Callback"""
            self.ser = serial.Serial(
                port=sel_port,
                baudrate=sel_baudrate,
                bytesize=serial.EIGHTBITS,
                parity=sel_parity,
                stopbits=serial.STOPBITS_ONE,
                timeout=1
            )

            if self.ser.is_open:
                self.serialRXThread_init() 
                self.keepAliveThread_init()
                print(f"Connected to {sel_port}")
                self.comm_status_signal.emit(f"Port: {sel_port}")

            self.running = True
            print(f"Connected to {self.ser.port} — opened: {self.ser.is_open}")

        except serial.SerialException as e:
            print(f"Error during port opening: {e}")
            self.running = False
            return
        
    def keepAliveThread_init(self):
        if not self.running:
            self.running = True
        self.keepAliveThread = threading.Thread(target=self.keepAliveRun, daemon=True)
        self.keepAliveThread.start()
        print("Thread keepalive started")
        
    def serialRXThread_init(self):
        if not self.running:
            self.running = True
        self.serialRXThread = threading.Thread(target=self.serialRXRun, daemon=True)
        self.serialRXThread.start()
        print("serialRXThread started")

    def is_connected(self):
        return self.ser is not None and self.ser.is_open

    def write(self, data: bytes|bytearray):
        if self.is_connected():
            try:
                self.ser.write(data)
                print("TX:", data.hex())
            except serial.SerialException as e:
                print("Serial ERROR:", e)

    def keepAlive_received(self):
        self._keepAlive_state = 0
        self._keepAlive_timer = time.monotonic()
        self.ledStatus_signal.emit("background-color: green; border-radius: 10px;")

    def keepAlive_start(self):
        self._keepAlive_state = 0

    def keepAliveRun(self):
        while self.running:
            if(self._keepAlive_state == 0):
                try:
                    if self.ser and self.ser.is_open:
                        self.sendGetInfo()
                        self._keepAlive_timer = time.monotonic()
                        self._keepAlive_state = 1 
                        
                except (serial.SerialException, OSError) as e:
                    print(f"Hardware ERROR: {e}")
                    self.stop_serial_safely()
                    break # Exit from thread

            elif (self._keepAlive_state == 1):
                if time.monotonic() - self._keepAlive_timer > 5:
                    print("Timeout keepAlive")
                    self.ledStatus_signal.emit("background-color: red; border-radius: 10px;")
                    self._keepAlive_state = 2
            else:
                pass


            time.sleep(1)
        
    def serialRXRun(self):
        while self.running:
            try:
                if self.ser and self.ser.is_open:
                    data = self.ser.read_all()
                    if data:
                        self.rx_buffer.extend(data)
                        self.process_rx_data()
                        #print("RX:", data)

                    self._check_timeouts()

            except (serial.SerialException, OSError) as e:
                print(f"Hardware ERROR: {e}")
                self.stop_serial_safely()
                break # Exit from thread

            time.sleep(0.01)

    def stop_serial_safely(self):
        self.running = False
        if self.ser:
            try:
                self.ser.close()
            except:
                pass
        # Comunica alla UI che la porta è caduta
        self.comm_status_signal.emit("Port: Error")
        self._keepAlive_state = 2
        self.ledStatus_signal.emit("background-color: grey; border-radius: 10px;")
            
    def process_rx_data(self):
        """Check RX buffer for valid packet"""
        while len(self.rx_buffer) >= HEADER_LEN + LENGTH_LEN:
            # Check header
            if self.rx_buffer[0] != HEADER_BYTE_0 or self.rx_buffer[1] != HEADER_BYTE_1:
                self.rx_buffer.pop(0)
                continue

            if len(self.rx_buffer) < REQ_ID_POS:
                break  # packet not complete

            packet_len = (self.rx_buffer[2] << 8) | self.rx_buffer[3]
            if (len(self.rx_buffer)- REQ_ID_POS) < packet_len:
                break  # wait for others bytes

            packet_len += (HEADER_LEN + LENGTH_LEN)
            packet = self.rx_buffer[:packet_len]

            del self.rx_buffer[:packet_len]
            print("RX_pack:", packet.hex())
            
            if self.verify_crc(packet):
                self.handle_packet(packet)
            else:
                print("Wrong CRC, packet discarded\n")
                
    def verify_crc(self, packet):
        received_crc = packet[-CHECKSUM_LEN:]
        received_crc = int.from_bytes(received_crc, byteorder='big', signed = False) 

        computed_crc = crc16_with_preset(packet[:-CHECKSUM_LEN], 'CRC-16-XMODEM')

        if received_crc == computed_crc:
            return True
        else:
            return False
    
    def _check_timeouts(self):
        if time.monotonic() > self._comm_deadline:
            if self.state == BootloaderState.WAIT_PROGRAM_ACK:
                if self.comm_retry < self.COMM_MAX_RETRY:
                    self.comm_retry += 1
                    self.log_signal.emit(
                        f"Timeout PROGRAM ACK → retry {self.comm_retry}/{self.COMM_MAX_RETRY}"
                    )
                    self._send_next_chunk()
                    self._comm_deadline = time.monotonic() + 0.2
                else:
                    self.log_signal.emit("PROGRAM FAILED: retries exhausted")
                    self._enter_state(BootloaderState.ERROR)
            elif self.state == BootloaderState.WAIT_ERASE_ACK:
                if self.comm_retry < self.COMM_MAX_RETRY:
                    self.comm_retry += 1
                    self.log_signal.emit(
                        f"Timeout ERASE ACK → retry {self.comm_retry}/{self.COMM_MAX_RETRY}"
                    )
                    self.sendErase(fwSize)
                    self._comm_deadline = time.monotonic() + 0.2
                else:
                    self.log_signal.emit("ERASE FAILED: retries exhausted")
                    self._enter_state(BootloaderState.ERROR)
            elif self.state == BootloaderState.WAIT_CHECK_APP_ACK:
                if self.comm_retry < self.COMM_MAX_RETRY:
                    self.comm_retry += 1
                    self.log_signal.emit(
                        f"Timeout ChecKApp ACK → retry {self.comm_retry}/{self.COMM_MAX_RETRY}"
                    )
                    self.sendCheckApp()
                    self._comm_deadline = time.monotonic() + 0.2
                else:
                    self.log_signal.emit("CheckAPP FAILED: retries exhausted")
                    self._enter_state(BootloaderState.ERROR)

    def _enter_state(self, new_state: BootloaderState):
        self.state = new_state
        self.log_signal.emit(f"[STATE] → {new_state.name}")

        match new_state:
            case BootloaderState.INIT_UPDATE:
                self.sendInitUpdate()
                self._enter_state(BootloaderState.WAIT_INIT_UPDATE_ACK)
                
            case BootloaderState.WAIT_INIT_UPDATE_ACK:
                pass
                
            case BootloaderState.ERASE:
                self.comm_retry = 0
                self.sendErase(fwSize)
                self._comm_deadline = time.monotonic() + 0.2
                self._enter_state(BootloaderState.WAIT_ERASE_ACK)

            case BootloaderState.WAIT_ERASE_ACK:
                pass

            case BootloaderState.PROGRAM:
                self.comm_retry = 0
                self._send_next_chunk()
                self._comm_deadline = time.monotonic() + 0.2
                self._enter_state(BootloaderState.WAIT_PROGRAM_ACK)
                
            case BootloaderState.WAIT_PROGRAM_ACK:
                pass
            
            case BootloaderState.CHECK_APP:
                self.comm_retry = 0
                self.sendCheckApp()
                self._comm_deadline = time.monotonic() + 0.2
                self._enter_state(BootloaderState.WAIT_CHECK_APP_ACK)

            case BootloaderState.WAIT_CHECK_APP_ACK:
                pass

            case BootloaderState.DONE:
                self.log_signal.emit(">>> Flash operation successfully completed.")
                self.sendLaunch()
                self.state = BootloaderState.IDLE

            case BootloaderState.ERROR:
                self.log_signal.emit("!!! Error in bootloader sequence!!!")
                self.state = BootloaderState.IDLE

            case _:
                self.log_signal.emit("State not valid.")        
##############
#packet_manager
##############
    def handle_packet(self, packet):
        if(packet[REQ_ID_POS] == request_id_code.ID_BOOTLOADER.value):
            print("bootloader")
            if(packet[REQ_CMD_POS] == request_cmd_code.CMD_BOOTLOADER_INFO.value):

                bv_major = packet[PAYLOAD_POS]
                bv_minor = packet[PAYLOAD_POS + 1]
                bv_build = (packet[PAYLOAD_POS + 2] << 8) | packet[PAYLOAD_POS + 3]

                av_major = packet[PAYLOAD_POS + 4]
                av_minor = packet[PAYLOAD_POS + 5]
                av_build = (packet[PAYLOAD_POS + 6] << 8) | packet[PAYLOAD_POS + 7]
                isFwAppPresent = packet[PAYLOAD_POS + 8]

                versionBoot_string = f"{bv_major}.{bv_minor}.{bv_build}"
                if isFwAppPresent:
                    versionApp_string = f"{av_major}.{av_minor}.{av_build}"
                else:
                    versionApp_string = "App Not Present"
                
                bl_version_str =  f"Bootloader: v{versionBoot_string}"
                app_version_str =  f"App: v{versionApp_string}"

                self.app_version_signal.emit(app_version_str)
                self.bl_version_signal.emit(bl_version_str)

                self.keepAlive_received()
                
            elif(packet[REQ_CMD_POS] == request_cmd_code.CMD_BOOTLOADER_HOOK.value):
                ack = ""
                if packet[PAYLOAD_POS] == 1:
                    ack = "OK"
                else:
                    ack = "KO"
                    
                self.log_signal.emit("--- Device Connect --- {ack}")
                
            elif packet[REQ_CMD_POS] == request_cmd_code.CMD_BOOTLOADER_ERASE.value:
                ack = "OK" if packet[PAYLOAD_POS] == 1 else "KO"
                self.log_signal.emit(f"--- Erase --- {ack}")

                if self.state == BootloaderState.WAIT_ERASE_ACK:
                    if ack == "OK":
                        self.comm_retry = 0
                        self._enter_state(BootloaderState.PROGRAM)
                    else:
                        self._enter_state(BootloaderState.ERROR)

            elif packet[REQ_CMD_POS] == request_cmd_code.CMD_BOOTLOADER_INIT_UPDATE.value:
                if (packet[PAYLOAD_POS] == 1 and packet[PAYLOAD_POS + 1] == 1):
                        ack = "OK" 
                elif (packet[PAYLOAD_POS] == 1) and (packet[PAYLOAD_POS + 1] == 0):
                    ack = "KO: Firmware Old"
                elif (packet[PAYLOAD_POS] == 0) and (packet[PAYLOAD_POS + 1] == 1):
                    ack = "KO: Size is too big"
                else:
                    ack = "KO: Firmware Old, Size is too big"

                self.log_signal.emit(f"--- Init Update --- {ack}")

                if self.state == BootloaderState.WAIT_INIT_UPDATE_ACK:
                    if ack == "OK":
                        self._enter_state(BootloaderState.PROGRAM)
                    else:
                        self._enter_state(BootloaderState.ERROR)
                        
            elif packet[REQ_CMD_POS] == request_cmd_code.CMD_BOOTLOADER_PROGRAM.value:
                ack = "OK" if packet[PAYLOAD_POS] == 1 else "KO"
                self.log_signal.emit(f"--- Program --- {ack}")

                if self.state == BootloaderState.WAIT_PROGRAM_ACK:
                    if ack == "OK":
                        self.comm_retry = 0
                        self.current_chunk_index += 1
                        self._enter_state(BootloaderState.PROGRAM)

            elif packet[REQ_CMD_POS] == request_cmd_code.CMD_BOOTLOADER_CHECK_APP.value:
                ack = "OK" if packet[PAYLOAD_POS] == 1 else "KO"
                self.log_signal.emit(f"--- Check App --- {ack}")

                if self.state == BootloaderState.WAIT_PROGRAM_ACK:
                    if ack == "OK":
                        self._enter_state(BootloaderState.DONE)
                    else:
                        self._enter_state(BootloaderState.ERROR)

            elif(packet[REQ_CMD_POS] == request_cmd_code.CMD_BOOTLOADER_LAUNCH_APP.value):
                ack = ""
                if packet[PAYLOAD_POS] == 1:
                    ack = "OK"
                else:
                    ack = "KO"

                self.log_signal.emit(f"--- APP Launch --- {ack}")
            else:
                print("cmd not found")

        elif (packet[REQ_ID_POS] == request_id_code.ID_APP.value):
            print("app")
        else:
            print("packet id not found")
        return


    ##################
    #Send Request  
    ##################     
    
    def sendLaunch(self):
        packet = preparePacket(request_id_code.ID_BOOTLOADER.value, request_cmd_code.CMD_BOOTLOADER_LAUNCH_APP.value, None)
        self.write(packet)
        
    def sendGetInfo(self):
        packet = preparePacket(request_id_code.ID_BOOTLOADER.value, request_cmd_code.CMD_BOOTLOADER_INFO.value, None)
        self.write(packet)

    def sendErase(self, len):
        addr_bytes = FIRST_APP_ADDR.to_bytes(4, byteorder='big')
        lunghezza_bytes = len.to_bytes(2, byteorder='big')
        packet = preparePacket(request_id_code.ID_BOOTLOADER.value, 
                               request_cmd_code.CMD_BOOTLOADER_ERASE.value, 
                               addr_bytes + lunghezza_bytes) #inserire primo indirizzo file aggiornamento
        self.write(packet)

    def sendAppErase(self):
        self.sendErase(MAX_APPFW_SIZE)
        
    def sendInitUpdate(self):
        packet = preparePacket(request_id_code.ID_BOOTLOADER.value, request_cmd_code.CMD_BOOTLOADER_INIT_UPDATE.value, bytes([0x01, 0x02, 0x01, 0x02, 0x11, 0x12])) #inserire, versione FW UPDATE(4bytes) e lunghezza FW (2bytes)
        self.write(packet)
        
    def sendCheckApp(self):
        packet = preparePacket(request_id_code.ID_BOOTLOADER.value, request_cmd_code.CMD_BOOTLOADER_CHECK_APP.value, None)
        self.write(packet)

    #########################
    #start flashing thread 
    ############################
    def start_bootloader_sequence(self):
        if not chunks:
            self.log_signal.emit("No file loaded.")
            return

        if self.state != BootloaderState.IDLE:
            self.log_signal.emit("Bootloader already running")
            return

        self.total_chunks = len(chunks)
        self.current_chunk_index = 0
        self.log_signal.emit(">>> Flashing operation start...")
        self._enter_state(BootloaderState.ERASE)

    def _send_next_chunk(self):
        if self.current_chunk_index >= self.total_chunks:
            self._enter_state(BootloaderState.CHECK_APP)
            return

        chunk = chunks[self.current_chunk_index]
        bChunk_max_size = chunkMaxSize.to_bytes(2, byteorder='big')
        bCurrent_chunk_index = self.current_chunk_index.to_bytes(2, byteorder='big')
        bChunk_size = len(chunk).to_bytes(2, byteorder='big')
        payload = bytearray()
        payload.extend(bChunk_max_size)
        payload.extend(bCurrent_chunk_index)
        payload.extend(bChunk_size)
        payload.extend(chunk)

        packet = preparePacket(
            request_id_code.ID_BOOTLOADER.value,
            request_cmd_code.CMD_BOOTLOADER_PROGRAM.value,
            payload
        )
        self.write(packet)
        self.log_signal.emit(f"PROGRAM CHUNK # {self.current_chunk_index}")



        
    
        
        
#header --------------------------------------------------------------------------------
import time
from machine import Pin, I2C

from lib_esp.master import MasterBoard #ใช้สำหรับเชื่อมต่อ master board
from lib_esp.d_output import PCF8574 #ใช้สำหรับเชื่อมต่อ led and relay board

from lib_esp.firebase_client import Firebase_Client #ใช้สำหรับเชื่อมต่อกับ firebase

#define --------------------------------------------------------------------------------
#ตั้งค่า WiFi
ssid = "CHEARAVANONT-U-TIT 2"
password = "Chea2211"

#ตั้งค่า i2c
i2c = I2C(0, scl=Pin(7), sda=Pin(6))

#ตั้งค่า Master Board
master_board = MasterBoard()
master_uid = master_board.get_uid()
last_cmd_check_time_master_data = time.ticks_ms() #สำหรับเช็คสถานะการทำงานของ Master Board
cmd_check_interval_ms_master_data = 10000 #ระยะเวลาการเช็คสถานะการทำงานของ Master Board

#ตั้งค่า Relay Board
relay_board = PCF8574(i2c, address=0x21)
last_sent_relay_data = {}
last_cmd_check_time_relay_data = time.ticks_ms()
cmd_check_interval_ms_relay_data = 5000


#ตั้งค่า Firebase
firebase = Firebase_Client(master_uid)

#program fucntions --------------------------------------------------------------------------------
def get_current_data(): #เช็คสถานะการทำงานแต่ละ Board
    master_data = master_board.get_status()
    relay_data = relay_board.get_states() if 'relay_board' in globals() else None

    return master_data, relay_data

#main program --------------------------------------------------------------------------------
while True:
    firebase.ensure_connection(ssid, password) #เชื่อมต่อ wifi
    if firebase.is_connected: #เช็คการเชื่อมต่อกับ firebase
        master_board.set_status("online")
        master_data, relay_data = get_current_data()
        
        #การควบคุม master board
        if (time.ticks_diff(time.ticks_ms(), last_cmd_check_time_master_data)) > cmd_check_interval_ms_master_data:
            firebase.send_status_update("Master_Board",master_data)
            cmd_check_interval_ms_master_data = time.ticks_ms()
            
        #การควบคุม relay board
        if (time.ticks_diff(time.ticks_ms(), last_cmd_check_time_relay_data)) > cmd_check_interval_ms_relay_data:
            if relay_data != last_sent_relay_data:
                firebase.send_status_update("Relay_Board",relay_data)
                last_sent_relay_data = relay_data
            status = firebase.get_status_path("relay_board")
            if status:
                for ch,status in status["channels"].items():
                    pin_index = relay_board.get_pin_index_from_json(ch)
                    if status.lower() == 'on':
                        relay_board.set_pin(pin_index, True)
                    elif status.lower() == 'off':
                        relay_board.set_pin(pin_index, False)
                master_data, relay_data  = get_current_data()
                last_sent_relay_data = relay_data
            last_cmd_check_time_relay_data = time.ticks_ms()
            
    else:
        master_board.set_status("offine")
        firebase_send_status_update("Master_Board",master_board.get_status())
    time.sleep(0.5)


#header --------------------------------------------------------------------------------
import time
from machine import Pin, I2C

from lib_esp.master import MasterBoard #ใช้สำหรับเชื่อมต่อ master board
from lib_esp.rotary_encoder import RotaryEncoder #ใช้สำหรับเชื่อมต่อ rotary board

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

#ตั้งค่า rotary board
CLK_PIN = 3
DT_PIN = 10
SW_PIN = 2
rotary_encoder = RotaryEncoder(clk_pin=CLK_PIN, dt_pin=DT_PIN, sw_pin=SW_PIN)

#ตั้งค่า Firebase
firebase = Firebase_Client(master_uid)

#program fucntions --------------------------------------------------------------------------------
def get_current_data(): #เช็คสถานะการทำงานแต่ละ Board
    master_data = master_board.get_status()
    
    return master_data

#main program --------------------------------------------------------------------------------
while True:
    firebase.ensure_connection(ssid, password) #เชื่อมต่อ wifi
    if firebase.is_connected: #เช็คการเชื่อมต่อกับ firebase
        master_board.set_status("online")
        master_data = get_current_data()
        
        #การควบคุม master board
        if (time.ticks_diff(time.ticks_ms(), last_cmd_check_time_master_data)) > cmd_check_interval_ms_master_data:
            firebase.send_status_update("Master_Board",master_data)
            cmd_check_interval_ms_master_data = time.ticks_ms()
            
        #การควบคุม rotary board
        current_position = rotary_encoder.get_position()
        if rotary_encoder.is_pressed():
            print("ปุ่มถูกกด! ค่าปัจจุบัน:", current_position)
            firebase.send_status_update("Rotary_Board",rotary_encoder.pack_json(current_position))
            
    else:
        master_board.set_status("offine")
        firebase_send_status_update("Master_Board",master_board.get_status())
    time.sleep(0.5)


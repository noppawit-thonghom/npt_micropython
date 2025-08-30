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

#ตั้งค่า LED Board
led_board = PCF8574(i2c, address=0x20)
last_sent_led_data = {} #เก็บค่าการส่งข้อมูลล่าของของ LED Board
last_cmd_check_time_led_data = time.ticks_ms() #สำหรับเช็คสถานะการทำงานของ LED Board
cmd_check_interval_ms_led_data = 5000 #ระยะเวลาการเช็คสถานะการทำงานของ LED Board

#ตั้งค่า Firebase
firebase = Firebase_Client(master_uid)

#program fucntions --------------------------------------------------------------------------------
def get_current_data(): #เช็คสถานะการทำงานแต่ละ Board
    master_data = master_board.get_status()
    led_data = led_board.get_states() if 'led_board' in globals() else None

    return master_data, led_data

#main program --------------------------------------------------------------------------------
while True:
    firebase.ensure_connection(ssid, password) #เชื่อมต่อ wifi
    if firebase.is_connected: #เช็คการเชื่อมต่อกับ firebase
        master_board.set_status("online")
        master_data, led_data = get_current_data()
        
        #การควบคุม master board
        if (time.ticks_diff(time.ticks_ms(), last_cmd_check_time_master_data)) > cmd_check_interval_ms_master_data:
            firebase.send_status_update("Master_Board",master_data)
            cmd_check_interval_ms_master_data = time.ticks_ms()
            
        #การควบคุม led board
        if (time.ticks_diff(time.ticks_ms(), last_cmd_check_time_led_data)) > cmd_check_interval_ms_led_data:
            if led_data != last_sent_led_data:
                firebase.send_status_update("LED_Board",led_data)
                last_sent_led_data = led_data
            status = firebase.get_status_path("led_board")
            if status:
                for ch,status in status["channels"].items():
                    pin_index = led_board.get_pin_index_from_json(ch)
                    if status.lower() == 'on':
                        led_board.set_pin(pin_index, True)
                    elif status.lower() == 'off':
                        led_board.set_pin(pin_index, False)
                master_data, led_data = get_current_data()
                last_sent_led_data = led_data
            last_cmd_check_time_led_data = time.ticks_ms()
            
    else:
        master_board.set_status("offine")
        firebase_send_status_update("Master_Board",master_board.get_status())
    time.sleep(0.5)

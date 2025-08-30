#header --------------------------------------------------------------------------------
import time
from machine import Pin, I2C

from lib_esp.master import MasterBoard #ใช้สำหรับเชื่อมต่อ master board
from lib_esp.a_input import ADS1015 #ใช้สำหรับเชื่อมต่อ analog board
from lib_esp.oled_display import OLED_Display #ใช้สำหรับเชื่อมต่อ oled board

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

#Analog Board
adc = ADS1015(i2c)
last_cmd_check_time_analog_data = time.ticks_ms()
cmd_check_interval_ms_analog_data = 5000

#OLED Board
oled_board = OLED_Display(i2c, address=0x3C)
last_oled_commands = {}


#ตั้งค่า Firebase
firebase = Firebase_Client(master_uid)

#program fucntions --------------------------------------------------------------------------------
def get_current_data(): #เช็คสถานะการทำงานแต่ละ Board
    master_data = master_board.get_status()
    analog_data = adc.get_all_sensor_readings(True)

    return master_data, analog_data

def update_main_display(data : dict):
    oled_board.clear()
    oled_board.text(f"Temp: {data["temp"]} C", 0, 0)
    oled_board.text(f"LDR: {data["ldr"]}", 0, 16)
    oled_board.text(f"VR: {data["vr"]}", 0, 32)
    oled_board.display()

update_main_display(adc.get_all_sensor_readings(True))


#main program --------------------------------------------------------------------------------
while True:
    firebase.ensure_connection(ssid, password) #เชื่อมต่อ wifi
    if firebase.is_connected: #เช็คการเชื่อมต่อกับ firebase
        master_board.set_status("online")
        master_data, analog_data = get_current_data()
        
        if oled_board.display_until_time > 0 and time.ticks_diff(time.ticks_ms(), oled_board.display_until_time) >= 0:
            oled_board.restore_display()

        #การควบคุม master board
        if (time.ticks_diff(time.ticks_ms(), last_cmd_check_time_master_data)) > cmd_check_interval_ms_master_data:
            firebase.send_status_update("Master_Board",master_data)
            cmd_check_interval_ms_master_data = time.ticks_ms()
            
        #การควบคุม analog board
        if (time.ticks_diff(time.ticks_ms(), last_cmd_check_time_analog_data)) > cmd_check_interval_ms_analog_data:
            firebase.send_status_update("Analog_Board",analog_data)
            last_cmd_check_time_analog_data = time.ticks_ms()

        #การควบคุม oled board
        status = firebase.get_status_path("oled_board")
        if status:
            oled_command_text = status['terminal']
            oled_board.display_once(oled_command_text)
            firebase.clear_status("oled_board","terminal")
            
        if oled_board.display_until_time == 0:
            update_main_display(adc.get_all_sensor_readings(True))

    else:
        master_board.set_status("offine")
        firebase_send_status_update("Master_Board",master_board.get_status())
    time.sleep(0.5)



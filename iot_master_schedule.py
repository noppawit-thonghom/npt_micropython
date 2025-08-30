# main.py
import time
import utime  # เพิ่มบรรทัดนี้เข้ามา
import network
from lib_esp.firebase_client import Firebase_Client
from lib_esp.rtc_sync import RtcSync
from lib_esp.master import MasterBoard
import ujson

# กำหนดค่าของคุณ
ssid = "CHEARAVANONT-U-TIT 2"
password = "Chea2211"
master_board = MasterBoard()
master_uid = master_board.get_uid()
# UTC offset สำหรับประเทศไทยคือ +7 ชั่วโมง
# 7 ชั่วโมง * 60 นาที/ชั่วโมง * 60 วินาที/นาที = 25200 วินาที
UTC_OFFSET_SECONDS = 7 * 60 * 60

rtc_sync = RtcSync(ssid, password)
firebase_client = Firebase_Client(master_uid)

def control_device(device_id, channels):
    print(f"Executing action for device '{device_id}'")
    for channel, action in channels.items():
        if device_id == "led_board":
            if action == "on":
                print(f"Turning on LED channel {channel}")
            else:
                print(f"Turning off LED channel {channel}")
        elif device_id == "relay_board":
            if action == "on":
                print(f"Turning on Relay channel {channel}")
            else:
                print(f"Turning off Relay channel {channel}")

def main():
    if not rtc_sync.sync_from_ntp(disconnect_after_sync=False):
        firebase_client.ensure_connection(ssid, password)
    else:
        firebase_client.is_connected = True

    while True:
        schedules = firebase_client.get_schedules()

        # รับเวลา UTC จาก RTC
        utc_time_tuple = utime.localtime(utime.time())

        # เพิ่ม UTC Offset เพื่อแปลงเป็นเวลาท้องถิ่น
        local_time_seconds = utime.mktime(utc_time_tuple) + UTC_OFFSET_SECONDS
        local_time_tuple = utime.localtime(local_time_seconds)
        
        current_hour = "{:02d}".format(local_time_tuple[3])
        current_minute = "{:02d}".format(local_time_tuple[4])
        current_time_str = f"{current_hour}:{current_minute}"
        
        if schedules:
            print("Schedules fetched successfully.")
            print(f"Current time is {current_time_str}")

            for schedule_id, schedule_data in schedules.items():
                if 'startTime' in schedule_data and 'endTime' in schedule_data and 'actions' in schedule_data:
                    start_time = schedule_data['startTime']
                    end_time = schedule_data['endTime']
                    
                    if start_time <= current_time_str <= end_time:
                        print(f"Time match for schedule '{schedule_id}' ({start_time} - {end_time})")
                        
                        actions = schedule_data['actions']
                        for device_id, channels in actions.items():
                            control_device(device_id, channels)
                    else:
                        print(f"Schedule '{schedule_id}' is not active at {current_time_str}.")
        else:
            print("No schedules found or failed to retrieve.")

        utime.sleep(60)

if __name__ == "__main__":
    main()


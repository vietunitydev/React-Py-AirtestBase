from airtest.core.api import *

dev = connect_device("android:///10.20.21.185:40577")

print(dev.get_display_info())

snapshot(filename="test_connect.png", msg="Kiểm tra kết nối thành công")

print("Kết nối OK!")
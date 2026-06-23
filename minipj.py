import logging
from abc import ABC, abstractmethod

# ==========================================
# 4. CẤU HÌNH LOGGING THEO CHUẨN SRS
# ==========================================
logging.basicConfig(
    level=logging.DEBUG,
    format="[%(asctime)s] - [%(levelname)s] - [%(message)s]",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# ==========================================
# 2. ĐẶC TẢ KIẾN TRÚC CÁC LỚP (OOP Advanced)
# ==========================================

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_id: str, name: str):
        self._id = device_id
        self.name = name  # Gọi @name.setter để tự động chuẩn hóa
        self.__operating_hours = 0.0

    # Cơ chế đóng gói cho name
    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value: str):
        self._name = value.strip().upper()

    # Cơ chế đóng gói cho operating_hours (Chỉ đọc)
    @property
    def operating_hours(self):
        return self.__operating_hours

    # Hàm nội bộ hỗ trợ cộng thêm giờ làm việc (nghiệp vụ)
    def _add_operating_hours(self, hours: float):
        if hours > 0:
            self.__operating_hours += hours

    @abstractmethod
    def track_performance(self):
        pass

    @abstractmethod
    def run_diagnostic(self):
        pass

    # Nạp chồng toán tử
    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.operating_hours < other.operating_hours

    @staticmethod
    def validate_device_code(device_code: str):
        return len(device_code) == 10 and device_code.startswith("IOT")

    @classmethod
    def update_maintenance_cost(cls, new_cost):
        cls.base_maintenance_cost = new_cost


class ProductionRobot(BaseDevice):
    def __init__(self, device_id: str, name: str):
        super().__init__(device_id, name)
        self.completed_products = 0

    def track_performance(self):
        if self.operating_hours == 0:
            return 0.0
        return self.completed_products / (self.operating_hours * 50)

    def run_diagnostic(self):
        if self.completed_products > 10000:
            logger.warning(f"Thiết bị {self._id} chạy quá công suất, cần bảo dưỡng.")
            return f"Cần bảo dưỡng cơ khí. Chi phí: {self.base_maintenance_cost} VND"
        return "Trạng thái: An Toàn."


class ThermalSensor(BaseDevice):
    def __init__(self, device_id: str, name: str, safety_threshold: float):
        super().__init__(device_id, name)
        self.current_temperature = 0.0
        self.safety_threshold = safety_threshold

    def track_performance(self):
        return self.current_temperature - self.safety_threshold

    def run_diagnostic(self):
        if self.current_temperature > self.safety_threshold:
            logger.warning(f"Cảm biến {self._id} vượt ngưỡng an toàn!")
            return f"Cảnh báo nguy hiểm cấp 1. Chi phí: {self.base_maintenance_cost} VND"
        return "Trạng thái: An Toàn."


class HybridSmartActuator(ProductionRobot, ThermalSensor):
    # Đa kế thừa: Python xử lý MRO tự động 
    # MRO: HybridSmartActuator -> ProductionRobot -> ThermalSensor -> BaseDevice -> object
    def __init__(self, device_id: str, name: str, safety_threshold: float):
        BaseDevice.__init__(self, device_id, name)
        self.completed_products = 0
        self.current_temperature = 0.0
        self.safety_threshold = safety_threshold

    def track_performance(self):
        oee = ProductionRobot.track_performance(self)
        temp_diff = ThermalSensor.track_performance(self)
        return {"OEE": oee, "Temp Diff": temp_diff}

    def run_diagnostic(self):
        rob_diag = ProductionRobot.run_diagnostic(self)
        therm_diag = ThermalSensor.run_diagnostic(self)
        return f"Robot: {rob_diag} | Sensor: {therm_diag}"


# Lớp giả lập cho Duck Typing (Chức năng 6)
class MQTTEngineGateway:
    def process_stream(self, device):
        print(f"[Thành công]: Đẩy dữ liệu của {device._id} qua MQTT lên Cloud.")

class ERPReportGateway:
    def process_stream(self, device):
        print(f"[Thành công]: Đồng bộ số liệu {device._id} vào hệ thống ERP.")

def export_telemetry_data(data_gateway, device_object):
    # Duck Typing: Chỉ quan tâm tới việc có tồn tại hàm process_stream hay không
    data_gateway.process_stream(device_object)


# ==========================================
# 3. CHƯƠNG TRÌNH ĐIỀU KHIỂN CHÍNH (MENU)
# ==========================================
def main():
    devices_list = []
    current_device = None

    while True:
        print("\n" + "="*45)
        print("  HỆ THỐNG QUẢN LÝ THIẾT BỊ IOT SMART FACTORY")
        print("="*45)
        print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
        print("2. Xem thông tin thiết bị & Thứ tự kế thừa (MRO)")
        print("3. Check-in giờ vận hành & Cập nhật chỉ số hiệu suất")
        print("4. Thực thi quy trình tự chẩn đoán kỹ thuật (Diagnostic)")
        print("5. Cộng gộp thời gian tải & So sánh hao mòn")
        print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi")
        print("7. Thoát chương trình")
        
        try:
            choice = int(input("Chọn chức năng (1-7): "))
            if choice < 1 or choice > 7:
                print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
                continue
        except ValueError:
            logger.error("[Lỗi] (ERR-IOT-06): Người dùng nhập sai kiểu dữ liệu tại Menu.")
            print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
            continue

        if choice == 1:
            try:
                type_choice = int(input("Chọn phân loại thiết bị (1: Robot, 2: Cảm biến, 3: Hybrid): "))
                if type_choice not in [1, 2, 3]:
                    continue
                
                dev_id = input("Nhập Mã thiết bị (ví dụ IOT1234567): ")
                if not BaseDevice.validate_device_code(dev_id):
                    print("[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.")
                    continue
                    
                dev_name = input("Nhập Tên thiết bị: ")
                if not dev_name.strip():
                    print("[Lỗi]: Tên thiết bị không được để trống!")
                    continue
                
                if type_choice == 1:
                    new_dev = ProductionRobot(dev_id, dev_name)
                elif type_choice == 2:
                    threshold = float(input("Nhập ngưỡng nhiệt độ an toàn: "))
                    new_dev = ThermalSensor(dev_id, dev_name, threshold)
                elif type_choice == 3:
                    threshold = float(input("Nhập ngưỡng nhiệt độ an toàn: "))
                    new_dev = HybridSmartActuator(dev_id, dev_name, threshold)

                devices_list.append(new_dev)
                current_device = new_dev
                logger.info(f"Đã khởi tạo thành công thiết bị {new_dev._id}.")
                print(f"[Thành công]: Khởi tạo xong thiết bị {new_dev._id}.")
                
            except ValueError:
                logger.error("Dữ liệu đầu vào sai định dạng (số/chuỗi).")
                print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")

        elif choice == 2:
            if not current_device:
                print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                continue
            
            print(f"%-12s %-20s %-10s %-20s" % ("MÃ THIẾT BỊ", "TÊN CHUẨN HÓA", "GIỜ CHẠY", "NHÀ MÁY"))
            print(f"%-12s %-20s %-10.2f %-20s" % (current_device._id, current_device.name, current_device.operating_hours, current_device.factory_name))
            print("Chuỗi MRO ưu tiên:", [cls.__name__ for cls in current_device.__class__.__mro__])

        elif choice == 3:
            if not current_device:
                print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
                continue
            
            while True:
                try:
                    hours = float(input("Nhập số giờ vận hành mới phát sinh: "))
                    if hours <= 0:
                        print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")
                        continue
                    
                    current_device._add_operating_hours(hours)
                    
                    if isinstance(current_device, HybridSmartActuator):
                        current_device.completed_products += int(input("Nhập số sản phẩm hoàn thành: "))
                        current_device.current_temperature = float(input("Nhập nhiệt độ phòng máy hiện tại: "))
                    elif isinstance(current_device, ProductionRobot):
                        current_device.completed_products += int(input("Nhập số sản phẩm hoàn thành: "))
                    elif isinstance(current_device, ThermalSensor):
                        current_device.current_temperature = float(input("Nhập nhiệt độ phòng máy hiện tại: "))
                    
                    perf = current_device.track_performance()
                    print(f"[Thành công]: Cập nhật thành công. Chỉ số hiệu suất mới: {perf}")
                    break
                except ValueError:
                    logger.error("Nhập sai định dạng dữ liệu (Chức năng 3).")
                    print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Vui lòng nhập số hợp lệ.")

        elif choice == 4:
            if not current_device:
                print("[Lỗi] (ERR-IOT-02): Hệ thống chưa có thông tin thiết bị hoạt động.")
                continue
            res = current_device.run_diagnostic()
            print(f"[Thành công]: {res}")

        elif choice == 5:
            if not current_device:
                print("[Lỗi] (ERR-IOT-02): Hệ thống chưa có thông tin thiết bị hoạt động.")
                continue
            
            target_id = input("Nhập mã thiết bị đối ứng để so sánh: ")
            target_dev = next((d for d in devices_list if d._id == target_id), None)
            
            if not target_dev:
                print("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống (Không tìm thấy mã).")
                continue
            
            try:
                print(f"[Thành công]: Tổng số giờ của cả hai: {current_device + target_dev}")
                print(f"[Thành công]: {current_device._id} hao mòn ÍT HƠN {target_dev._id} đúng không? -> {current_device < target_dev}")
            except TypeError as e:
                logger.error("Xung đột toán tử.")
                print(e)

        elif choice == 6:
            if not current_device:
                print("[Lỗi] (ERR-IOT-02): Hệ thống chưa có thông tin thiết bị hoạt động.")
                continue
            
            print("1: MQTT Gateway | 2: ERP Gateway")
            gw_choice = input("Chọn Gateway: ")
            gateway_obj = MQTTEngineGateway() if gw_choice == "1" else ERPReportGateway() if gw_choice == "2" else "FakeObject"
            
            try:
                export_telemetry_data(gateway_obj, current_device)
            except AttributeError:
                logger.error("Duck Typing thất bại do thiếu hàm process_stream.")
                print("[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.")

        elif choice == 7:
            print("[Thành công]: Thoát chương trình giả lập an toàn.")
            break

if __name__ == "__main__":
    main()

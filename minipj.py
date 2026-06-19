from abc import ABC, abstractmethod

# --- 1. Abstract Base Class ---
class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code, device_name):
        if not self.validate_device_code(device_code):
            raise ValueError("ERR-IOT-01")
        self._device_code = device_code
        self._device_name = device_name.strip().upper()
        self.__operating_hours = 0

    @property
    def operating_hours(self):
        return self.__operating_hours

    @operating_hours.setter
    def operating_hours(self, value):
        if value < 0: raise ValueError("ERR-IOT-03")
        self.__operating_hours = value

    @abstractmethod
    def track_performance(self): pass

    @abstractmethod
    def run_diagnostic(self): pass

    def __add__(self, other):
        if not isinstance(other, BaseDevice): raise TypeError("ERR-IOT-04")
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice): raise TypeError("ERR-IOT-04")
        return self.operating_hours < other.operating_hours

    @staticmethod
    def validate_device_code(code):
        return len(code) == 10 and code[0].isalpha()

    @classmethod
    def update_maintenance_cost(cls, new_cost):
        cls.base_maintenance_cost = new_cost

# --- 2. Subclasses ---
class ProductionRobot(BaseDevice):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.completed_products = 0

    def track_performance(self):
        return f"Sản lượng: {self.completed_products} sản phẩm"

    def run_diagnostic(self):
        if self.completed_products > 10000:
            return "Cảnh báo: Bảo dưỡng gấp do vượt 10,000 sản phẩm!"
        return "Trạng thái ổn định."

class ThermalSensor(BaseDevice):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.current_temperature = 0.0
        self.safety_threshold = 80.0

    def track_performance(self):
        return f"Nhiệt độ: {self.current_temperature}°C"

    def run_diagnostic(self):
        if self.current_temperature > self.safety_threshold:
            return f"Nguy hiểm: Vượt ngưỡng nhiệt! ({self.current_temperature} > {self.safety_threshold})"
        return "Nhiệt độ an toàn."

class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code, device_name):
        super().__init__(device_code, device_name)
        self.current_temperature = 0.0
        self.safety_threshold = 80.0

# --- 3. Duck Typing Function ---
def export_telemetry_data(gateway, device):
    if not hasattr(gateway, 'process_stream'):
        raise AttributeError("ERR-IOT-05")
    gateway.process_stream(device)

class MockGateway:
    def process_stream(self, device):
        print(f"[Hệ thống]: Đang xuất dữ liệu thiết bị {device._device_code}...")

# --- 4. Main System ---
def main():
    devices_dict = {} # Lưu theo mã để dễ so sánh
    current_device = None

    while True:
        print("\n--- RIKKEI SMART FACTORY IOT SIMULATOR ---")
        print("1. Đăng ký | 2. Thông tin | 3. Check-in | 4. Chẩn đoán | 5. So sánh | 6. Xuất dữ liệu | 7. Thoát")
        choice = input("Chọn: ")

        try:
            if choice == '1':
                ctype = input("Loại (1:Robot, 2:Sensor, 3:Hybrid): ")
                code = input("Mã (10 ký tự): ")
                name = input("Tên: ")
                if ctype == '1': d = ProductionRobot(code, name)
                elif ctype == '2': d = ThermalSensor(code, name)
                elif ctype == '3': d = HybridSmartActuator(code, name)
                else: continue
                devices_dict[code] = d
                current_device = d
                print("[Thành công]: Đã đăng ký!")

            elif choice == '2':
                if not current_device: raise ValueError("ERR-IOT-02")
                print(f"MRO: {' -> '.join([c.__name__ for c in type(current_device).mro()])}")
                print(f"Tên: {current_device._device_name} | Giờ: {current_device.operating_hours}")

            elif choice == '5':
                if len(devices_dict) < 2: print("Cần ít nhất 2 thiết bị."); continue
                code_b = input("Nhập mã thiết bị so sánh: ")
                if code_b not in devices_dict: print("Không tìm thấy!"); continue
                d_b = devices_dict[code_b]
                print(f"A < B: {current_device < d_b}")
                print(f"Tổng giờ: {current_device + d_b}")

            elif choice == '6':
                export_telemetry_data(MockGateway(), current_device)

            elif choice == '7': break
        except Exception as e:
            print(f"[Lỗi]: {str(e)}")

if __name__ == "__main__":
    main()
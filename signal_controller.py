class TrafficSignalController:
    def __init__(self):
        self.base_time = 10       # minimum green time
        self.factor = 2           # seconds per vehicle
        self.max_time = 40

        self.yellow_time = 3
        self.red_time = 2

        self.current_lane = 0
        self.signal = "GREEN"
        self.timer = 0

        self.green_times = [10, 10, 10, 10]

    def calculate_green_times(self, lane_counts):
        times = []
        for count in lane_counts:
            t = self.base_time + count * self.factor
            t = min(t, self.max_time)
            times.append(t)
        self.green_times = times

    def start(self):
        self.signal = "GREEN"
        self.timer = self.green_times[self.current_lane]

    def update(self):
        # called once per second
        self.timer -= 1

        if self.timer > 0:
            return

        if self.signal == "GREEN":
            self.signal = "YELLOW"
            self.timer = self.yellow_time

        elif self.signal == "YELLOW":
            self.signal = "RED"
            self.timer = self.red_time

        elif self.signal == "RED":
            self.current_lane = (self.current_lane + 1) % 4
            self.signal = "GREEN"
            self.timer = self.green_times[self.current_lane]

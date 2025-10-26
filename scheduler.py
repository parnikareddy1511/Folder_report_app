import threading, time
from datetime import datetime, timedelta

FREQUENCY_MAP = {
    "Hourly": timedelta(hours=1),
    "Daily": timedelta(days=1),
    "Every 2 Days": timedelta(days=2),
    "Every 3 Days": timedelta(days=3),
    "Weekly": timedelta(weeks=1),
    "Fortnightly": timedelta(weeks=2),
    "Monthly": timedelta(days=30),
    "Every 6 Months": timedelta(days=182),
    "Yearly": timedelta(days=365)
}

class AutoScheduler:
    def __init__(self, start_dt, frequency, callback):
        self.next_run = start_dt
        self.frequency = FREQUENCY_MAP.get(frequency, timedelta(days=1))
        self.callback = callback
        self.running = True
        self.thread = threading.Thread(target=self.run_loop, daemon=True)
        self.thread.start()

    def run_loop(self):
        while self.running:
            now = datetime.now()
            if now >= self.next_run:
                try:
                    self.callback()
                except Exception as e:
                    print("Scheduled task failed:", e)
                self.next_run += self.frequency
            time.sleep(30)

    def stop(self):
        self.running = False
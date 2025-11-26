# scheduler.py
import schedule
import time
import threading


def schedule_task(func, interval_minutes: int):
    schedule.every(interval_minutes).minutes.do(func)

    def run_scheduler():
        while True:
            schedule.run_pending()
            time.sleep(1)

    thread = threading.Thread(target=run_scheduler, daemon=True)
    thread.start()

from datetime import datetime
import pytz

def get_current_time():
    india = pytz.timezone('Asia/Kolkata')
    now = datetime.now(india)
    return now.strftime("%Y-%m-%d %H:%M:%S")
import time

def retry(fn, attempts=3, base_delay=0.5):
    last = None
    for i in range(attempts):
        try: return fn()
        except Exception as exc:
            last = exc
            if i < attempts-1: time.sleep(base_delay * (2 ** i))
    raise last

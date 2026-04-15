from datetime import datetime
import pytz

# Institutional Standardization (GMT-3)
BRT_TZ = pytz.timezone("America/Sao_Paulo")

def get_now_brt() -> datetime:
    """
    Returns the current institutional timestamp in America/Sao_Paulo (UTC-3).
    Ensures absolute consistency across Telegram, Dashboard, and Logs.
    """
    return datetime.now(BRT_TZ)

def format_brt(dt: datetime = None, fmt: str = "%d/%m/%Y %H:%M:%S") -> str:
    """
    Formats a datetime in BRT. If None, uses current BRT time.
    """
    if dt is None:
        dt = get_now_brt()
    
    # Ensure dt is in BRT
    if dt.tzinfo is None:
        # Assume it was UTC and convert to BRT
        dt = pytz.utc.localize(dt).astimezone(BRT_TZ)
    else:
        dt = dt.astimezone(BRT_TZ)
        
    return dt.strftime(fmt)

def get_today_brt() -> datetime.date:
    """Returns today's date in BRT."""
    return get_now_brt().date()

from dataclasses import dataclass, field
from typing import Optional
from app.utils.helpers import utcnow_iso, pct_change


@dataclass
class Position:
    id: str
    symbol: str
    direction: str       # "LONG" | "SHORT"
    entry_price: float
    size_usd: float
    leverage: float
    signal_id: Optional[str] = None
    opened_at: str = field(default_factory=utcnow_iso)
    closed_at: Optional[str] = None
    exit_price: Optional[float] = None
    status: str = "open"  # "open" | "closed" | "liquidated"

    @property
    def pnl_pct(self) -> Optional[float]:
        if self.exit_price is None:
            return None
        raw = pct_change(self.entry_price, self.exit_price)
        return raw * self.leverage if self.direction == "LONG" else -raw * self.leverage

    @property
    def pnl_usd(self) -> Optional[float]:
        if self.pnl_pct is None:
            return None
        return self.size_usd * self.pnl_pct / 100

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "symbol": self.symbol,
            "direction": self.direction,
            "entry_price": self.entry_price,
            "size_usd": self.size_usd,
            "leverage": self.leverage,
            "signal_id": self.signal_id,
            "opened_at": self.opened_at,
            "closed_at": self.closed_at,
            "exit_price": self.exit_price,
            "status": self.status,
            "pnl_pct": self.pnl_pct,
            "pnl_usd": self.pnl_usd,
        }

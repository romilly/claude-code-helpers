"""A tiny design used by the collaboration tracer's tests."""

from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, amount: int) -> bool: ...


class FakePaymentGateway(PaymentGateway):
    def charge(self, amount: int) -> bool:
        return amount > 0


class Ledger:
    def record(self, amount: int) -> None:
        self.last = amount


class AuditingPaymentGateway(PaymentGateway):
    def __init__(self, ledger: Ledger) -> None:
        self._ledger = ledger

    def charge(self, amount: int) -> bool:
        self._ledger.record(amount)
        return True


class Priced:
    """A plain base class, not an ABC."""


class Basket(Priced):
    def __init__(self, prices: list[int]) -> None:
        self._prices = prices

    def total(self) -> int:
        return self._sum()

    def _sum(self) -> int:
        return sum(self._prices)


class PlaceOrder:
    def __init__(self, gateway: PaymentGateway) -> None:
        self._gateway = gateway

    def make_basket(self, prices: list[int]) -> Basket:
        return Basket(prices)

    def place(self, basket: Basket) -> bool:
        return self._gateway.charge(basket.total())

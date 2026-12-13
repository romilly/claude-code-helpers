"""A tiny design used by the collaboration tracer's tests."""

from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, amount: int) -> bool: ...


class FakePaymentGateway(PaymentGateway):
    def charge(self, amount: int) -> bool:
        return amount > 0


class Basket:
    def __init__(self, prices: list[int]) -> None:
        self._prices = prices

    def total(self) -> int:
        return self._sum()

    def _sum(self) -> int:
        return sum(self._prices)


class PlaceOrder:
    def __init__(self, gateway: PaymentGateway) -> None:
        self._gateway = gateway

    def place(self, basket: Basket) -> bool:
        return self._gateway.charge(basket.total())

from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP


class PricingStrategy(ABC):
    @abstractmethod
    def calculate_price(self, duration_hours):
        pass

class HourlyPricing(PricingStrategy):
    def calculate_price(self, duration_hours):
        return self._round_price(
            Decimal(str(duration_hours)) * Decimal('5.00')
        )

    def _round_price(self, amount):
        return amount.quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )

class FlatRatePricing(PricingStrategy):
    def calculate_price(self, duration_hours):
        return Decimal('20.00')

class EVPremiumPricing(PricingStrategy):
    def calculate_price(self, duration_hours):
        amount = Decimal(str(duration_hours)) * Decimal('8.00')
        return amount.quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )

class ParkingPriceCalculator:
    def __init__(self, strategy):
        self.strategy = strategy

    def calculate(self, duration_hours):
        if duration_hours <= 0:
            raise ValueError("Parking duration must be greater than zero.")

        return self.strategy.calculate_price(duration_hours)
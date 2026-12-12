from typing import Callable

class Derivative:
    @staticmethod
    def calc_derivative_central_difference(fn: Callable[[float | int],float],
                                           x: int | float,
                                           h: int | float) -> float:
        return (fn(x+h) - fn(x-h)) / (2*h)

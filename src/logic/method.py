from src.logic.derivative import Derivative
from src.models.segment import Segment
from src.core.exception import arguments_exception
from src.core.validator import validate
from typing import Callable


class bisection_method:
    __df = Derivative()

    def __init__(self, fn: Callable[[int | float], float]):
        self.__fn = fn

    @property
    def fn(self) -> Callable[[int | float], float]:
        return self.__fn

    @fn.setter
    def fn(self, new_fn: Callable[[int | float], float]) -> None:
        self.__fn = validate.validated_type(
            new_fn,
            Callable[[int | float], float],
            "new math function",
            "new math function must be Callable[[int | float], float]",
            arguments_exception,
        )

    def bisection_extrema(self, segment: Segment, eps: float, h: int | float):
        df_a = self.__df.calc_derivative_central_difference(self.__fn, segment.a, h)
        df_b = self.__df.calc_derivative_central_difference(self.__fn, segment.b, h)

        warning: str | None = None
        if df_a * df_b > 0:
            warning = (
                "На концах отрезка производная одного знака, "
                "экстремум может быть не гарантирован."
            )

        iter_count = 0
        while segment.abs() > eps:
            a = segment.a
            b = segment.b
            mid = a + (b - a) / 2
            df_mid = self.__df.calc_derivative_central_difference(self.__fn, mid, h)
            if abs(df_mid) < 1e-12:
                break
            if df_mid > 0:
                segment.b = mid
            else:
                segment.a = mid
            iter_count += 1

        root = segment.a + (segment.b - segment.a) / 2
        kind = self.classify_extremum(root, h)
        return root, self.__fn(root), iter_count, kind, warning

    def classify_extremum(self, root: float, h: int | float) -> str:
        df_left = self.__df.calc_derivative_central_difference(self.__fn, root - h, h)
        df_right = self.__df.calc_derivative_central_difference(self.__fn, root + h, h)
        if df_left < 0 < df_right:
            return "минимум"
        if df_left > 0 > df_right:
            return "максимум"
        return "не экстремум (точка перегиба/седла)"
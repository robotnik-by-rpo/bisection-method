from src.core.validator import validate
from src.core.exception import arguments_exception

class Segment:
    def __init__(self,
                 a: int | float,
                 b: int | float):
        self.__a: int | float = a
        self.__b: int | float = b

    @property
    def a(self) -> int | float:
        return self.__a
    
    @a.setter
    def a(self, new_a: int | float) -> None:
        self.__a = validate.validated_null_value(new_a,
                                                 "new a",
                                                 "new a must be a number",
                                                 arguments_exception)
        
    @property
    def b(self) -> int | float:
        return self.__b
    
    @b.setter
    def b(self, new_b: int | float) -> None:
        self.__b = validate.validated_null_value(new_b,
                                                 "new b",
                                                 "new b must be a number",
                                                 arguments_exception)
        
    def abs(self) -> float:
        return abs(self.__b - self.__a)
        
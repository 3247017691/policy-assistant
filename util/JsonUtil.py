import orjson
from dataclasses import is_dataclass, asdict, dataclass
from datetime import datetime, date
from decimal import Decimal
from typing import Any, Type, TypeVar

T = TypeVar("T")


class JsonUtil:

    @staticmethod
    def to_str(data: Any) -> str:
        """
        Will Python Objectsequence to JSON String.
        Support dataclass, datetime, date, Decimal.
        """

        def default(obj):
            if is_dataclass(obj):
                return asdict(obj)  # Will dataclass Convert to dict
            if isinstance(obj, (datetime, date)):
                return obj.isoformat()  # datetime/date Turn ISO FormatString
            if isinstance(obj, Decimal):
                return float(obj)  # Decimal Turn float
            raise TypeError(f"ObjectType {type(obj)} Unsequenced")

        return orjson.dumps(data, default=default).decode("utf-8")

    @staticmethod
    def to_obj(json_str: str, cls: Type[T] = None) -> Any:
        """
        Will JSON String Inverse To Python object.
        If cls Yes. dataclass, return dataclass Example.
        Otherwise,return. dict/list Like theoriginaltype.
        """
        obj = orjson.loads(json_str)
        if cls and is_dataclass(cls):
            return cls(**obj)
        return obj

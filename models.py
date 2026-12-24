from dataclasses import dataclass
from datetime import date


@dataclass
class Station:
    station_id: int
    esr_code: str
    station_name: str


@dataclass
class Cargo:
    cargo_id: int
    etsng_code: str
    cargo_name: str


@dataclass
class Wagon:
    wagon_id: int
    inventory_num: str
    status: str


@dataclass
class TransportOrder:
    order_id: int
    station_from: int
    station_to: int
    cargo_id: int
    wagon_id: int
    order_date: date
    status: str
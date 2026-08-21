from .base import BaseConfig
from .maindata import TahunAjaran, MataPelajaran
from .student import Student
from .assessment import Pengetahuan, Keterampilan, Midtest, Finaltest, Raport
from .archive import Archive

__all__ = [
    "BaseConfig",
    "TahunAjaran",
    "MataPelajaran",
    "Student",
    "Pengetahuan",
    "Keterampilan",
    "Midtest",
    "Finaltest",
    "Raport",
    "Archive",
]

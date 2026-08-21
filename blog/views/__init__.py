from .index import IndexView
from .public import SearchStudentView, StudentPublicDetailView, StudentPublicPDFView
from .pengetahuan import PengetahuanListView
from .keterampilan import KeterampilanListView
from .midtest import MidtestListView
from .finaltest import FinaltestListView
from .program import ProgramView

__all__ = [
    "IndexView",
    "SearchStudentView",
    "StudentPublicDetailView",
    "StudentPublicPDFView",
    "PengetahuanListView",
    "KeterampilanListView",
    "MidtestListView",
    "FinaltestListView",
    "ProgramView",
]

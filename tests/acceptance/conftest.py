import pytest
from driver import Sam3Driver
from dsl import SortingLine


@pytest.fixture(scope="session")
def sorting_line():
    return SortingLine(Sam3Driver())

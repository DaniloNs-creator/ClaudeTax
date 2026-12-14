from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PAGINAS = sorted(p.name for p in (Path(__file__).parent.parent / "paginas").glob("*.py"))


@pytest.mark.parametrize("pagina", PAGINAS)
def test_pagina_sem_erros(pagina):
    at = AppTest.from_file("../app.py", default_timeout=30)
    at.run()
    at.switch_page(f"paginas/{pagina}").run()
    assert not at.exception, at.exception

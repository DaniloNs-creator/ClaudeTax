"""Utilidades de formatação para a interface."""

from __future__ import annotations

from datetime import date


def brl(valor: float) -> str:
    s = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def pct(valor: float, casas: int = 2) -> str:
    return f"{valor * 100:.{casas}f}%".replace(".", ",")


def data_br(d: date) -> str:
    return d.strftime("%d/%m/%Y")


def hoje() -> date:
    return date.today()


def brl_delta(valor: float) -> str:
    """Delta para st.metric: o sinal precisa vir antes do "R$"."""
    sinal = "-" if valor < 0 else "+"
    return f"{sinal}{brl(abs(valor))}"

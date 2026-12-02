from datetime import datetime, timedelta

from app.domain.rules.reglas_agenda import existe_solapamiento


def test_horarios_que_se_superponen():
    inicio = datetime(2026, 12, 1, 10, 0)
    fin = inicio + timedelta(hours=1)

    inicio_existente = datetime(2026, 12, 1, 10, 30)
    fin_existente = inicio_existente + timedelta(hours=1)

    assert existe_solapamiento(
        inicio, fin, inicio_existente, fin_existente
    ) is True


def test_horarios_seguidos_no_se_superponen():
    inicio = datetime(2026, 12, 1, 10, 0)
    fin = inicio + timedelta(hours=1)

    inicio_existente = fin
    fin_existente = inicio_existente + timedelta(hours=1)

    assert existe_solapamiento(
        inicio, fin, inicio_existente, fin_existente
    ) is False


def test_horarios_separados_no_se_superponen():
    inicio = datetime(2026, 12, 1, 10, 0)
    fin = inicio + timedelta(hours=1)

    inicio_existente = datetime(2026, 12, 1, 12, 0)
    fin_existente = inicio_existente + timedelta(hours=1)

    assert existe_solapamiento(
        inicio, fin, inicio_existente, fin_existente
    ) is False
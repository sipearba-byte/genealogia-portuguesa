#!/usr/bin/env python3
"""Conversões de calendário para datas de assentos (só biblioteca padrão).

Uso:
  python3 conv_calendario.py juliano 1582 10 5      -> data gregoriana
  python3 conv_calendario.py gregoriano 1752 9 13   -> data juliana
  python3 conv_calendario.py rumi 1341 6            -> ano gregoriano aproximado
  python3 conv_calendario.py hijri 1300             -> ano gregoriano aproximado

Rumi e hijri são APROXIMADOS (ano e mês, não o dia). Para o dia exato usa uma
tabela de conversão oficial e confirma no assento.
"""
import sys


def _jdn_gregoriano(y, m, d):
    a = (14 - m) // 12
    y2, m2 = y + 4800 - a, m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045


def _jdn_juliano(y, m, d):
    a = (14 - m) // 12
    y2, m2 = y + 4800 - a, m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - 32083


def _de_jdn_gregoriano(j):
    a = j + 32044
    b = (4 * a + 3) // 146097
    c = a - 146097 * b // 4
    d = (4 * c + 3) // 1461
    e = c - 1461 * d // 4
    m = (5 * e + 2) // 153
    return 100 * b + d - 4800 + m // 10, m + 3 - 12 * (m // 10), e - (153 * m + 2) // 5 + 1


def _de_jdn_juliano(j):
    c = j + 32082
    d = (4 * c + 3) // 1461
    e = c - 1461 * d // 4
    m = (5 * e + 2) // 153
    return d - 4800 + m // 10, m + 3 - 12 * (m // 10), e - (153 * m + 2) // 5 + 1


def juliano_para_gregoriano(y, m, d):
    return _de_jdn_gregoriano(_jdn_juliano(y, m, d))


def gregoriano_para_juliano(y, m, d):
    return _de_jdn_juliano(_jdn_gregoriano(y, m, d))


def rumi_para_gregoriano_ano(ano_rumi, mes_rumi=1):
    """Ano rumi -> ano gregoriano aproximado (ano rumi começava em março).
    mes_rumi: 1=março ... 10=dezembro, 11=janeiro, 12=fevereiro (ordem fiscal).
    Válido com datas já alinhadas ao gregoriano (1917-1925); antes disso há
    diferença de dias e de ano. Resultado: aproximação."""
    return ano_rumi + 584 + (1 if mes_rumi >= 11 else 0)


def hijri_para_gregoriano_ano(ano_hijri):
    """Fórmula aproximada (erro até cerca de 1 ano)."""
    return round(ano_hijri - ano_hijri / 33 + 622)


def main(a):
    try:
        if a[0] == "juliano":
            print("gregoriano: %d-%02d-%02d" % juliano_para_gregoriano(*map(int, a[1:4])))
        elif a[0] == "gregoriano":
            print("juliano: %d-%02d-%02d" % gregoriano_para_juliano(*map(int, a[1:4])))
        elif a[0] == "rumi":
            m = int(a[2]) if len(a) > 2 else 1
            print("ano gregoriano aprox.: %d" % rumi_para_gregoriano_ano(int(a[1]), m))
        elif a[0] == "hijri":
            print("ano gregoriano aprox.: %d" % hijri_para_gregoriano_ano(int(a[1])))
        else:
            raise ValueError
    except (IndexError, ValueError, TypeError):
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Тесты для абстракции для БД :class:`InstructionDatabase`."""

# test_instr_db - tests for the object-oriented interface
# Copyright (C) 2026  The scraper-parser contributors

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import sqlite3
import tempfile
from typing import Final

import pytest

from database.instr_db import *


def test_get_pages() -> None:
    """Тест: получает одну страницу и сравнивает её с эталоном.

    Создаёт базу данных во временном файле (проверяя правильность
    SQL и работу метода :meth:`InstructionDatabase.bootstrap`),
    после чего вызывает :meth:`InstructionDatabase.get_pages`
    и проверяет, что первая страница совпадает с примером.

    Notes
    -----
    Временный файл создаётся с параметром ``delete=False``, так как
    без этого параметра Windows не позволит заново открыть файл для
    записи в него базы данных.
    """
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        idb: Final = InstructionDatabase.bootstrap(tmp.name)
        pages: Final = idb.get_pages()
        page1: Final = TargetPage(
            idx=1,
            link="https://admission.rudn.ru/undergraduate/timing/",
            kind=DocumentKind.PDF,
            topic=Topic.ADMISSIONS,
        )
        assert pages[0] == page1


def test_get_doc_instrs() -> None:
    """Тест: сравнивает инструкции для страниц 4 и 14 с эталонами.

    Страницы 4 и 14 выбраны из-за того, что они содержат разные
    инструкции и атрибуты.
    Как и :func:`test_get_pages`, тестирует на временной базе данных.
    Инструкции получает с помощью :meth:`InstructionDatabase.get_doc_instrs`.

    Notes
    -----
    Временный файл создаётся с параметром ``delete=False``, так как
    без этого параметра Windows не позволит заново открыть файл для
    записи в него базы данных.
    """
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        idb: Final = InstructionDatabase.bootstrap(tmp.name)
        inst4: Final = [
            Instruction(
                step=1,
                inst=Mnemonic.DOWNLOAD_TARGET,
                attrs={"tag": "a", "data-editor": "pdf.link"},
            )
        ]
        inst14: Final = [
            Instruction(
                step=1,
                inst=Mnemonic.EXTRACT_SUBTREE,
                attrs={
                    "tag": "section",
                    "class": frozenset({"page-subtitle-help"}),
                },
            ),
            Instruction(
                step=2,
                inst=Mnemonic.EXTRACT_SUBTREE,
                attrs={"tag": "section", "class": frozenset({"main"})},
            ),
        ]
        assert idb.get_doc_instrs(4) == inst4
        assert idb.get_doc_instrs(14) == inst14


def test_get_doc_instrs_branch_tgt() -> None:
    """Тест: проверяет разбор целочисленного атрибута branch-tgt."""
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        idb: Final = InstructionDatabase.bootstrap(tmp.name)
        with sqlite3.connect(tmp.name) as conn:
            conn.execute(
                "insert into doc_inst (doc, step, inst) values (?, ?, ?)",
                (6, 2, Mnemonic.IF_MATCHES.value),
            )
            conn.execute(
                "insert into inst_attr (doc, step, kind, val) values (?, ?, ?, ?)",
                (6, 2, "tag", "div"),
            )
            conn.execute(
                "insert into inst_attr (doc, step, kind, val) values (?, ?, ?, ?)",
                (6, 2, "branch-tgt", "1"),
            )
            conn.commit()
        instrs: Final = idb.get_doc_instrs(6)
        assert instrs[-1] == Instruction(
            step=2,
            inst=Mnemonic.IF_MATCHES,
            attrs={"tag": "div", "branch-tgt": 1},
        )


def test_get_doc_instrs_invalid_branch_tgt() -> None:
    """Тест: проверяет ошибку при нечисловом branch-tgt."""
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        idb: Final = InstructionDatabase.bootstrap(tmp.name)
        with sqlite3.connect(tmp.name) as conn:
            conn.execute(
                "insert into doc_inst (doc, step, inst) values (?, ?, ?)",
                (6, 2, Mnemonic.IF_MATCHES.value),
            )
            conn.execute(
                "insert into inst_attr (doc, step, kind, val) values (?, ?, ?, ?)",
                (6, 2, "branch-tgt", "bad"),
            )
            conn.commit()
        with pytest.raises(ValueError, match="bad"):
            idb.get_doc_instrs(6)

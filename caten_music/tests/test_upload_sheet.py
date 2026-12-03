# tests/test_upload_sheet.py

import pytest

from caten_music.routes.files import SHEET_MAX_BYTES, check_sheet_upload

PDF = b'%PDF-1.4\n...'


@pytest.mark.parametrize(
    'sid, data, ok',
    [
        ('1010066', PDF, True),
        ('1010066', b'', False),
        ('1010066', b'<html>not a pdf', False),
        ('1010066', b'%PDF-' + b'0' * SHEET_MAX_BYTES, False),
        ('../../x', PDF, False),
        ('101006', PDF, False),
        ('abcdefg', PDF, False),
    ],
)
def test_check_sheet_upload(sid, data, ok):
    assert (check_sheet_upload(sid, data) is None) == ok

from io import BytesIO

import pytest
from PIL import Image

from webdevo.cover import make_cover


@pytest.mark.parametrize("style", ["range", "list"])
def test_cover_is_jpeg_of_expected_size(style):
    img = Image.open(BytesIO(make_cover("Read the Bible in 6 Months", "180 Days", style)))
    assert img.format == "JPEG" and img.size == (1600, 2560)

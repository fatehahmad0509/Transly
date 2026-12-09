import io

from PIL import Image

from app.services.translation_service import _prepare_for_model
from app.utils.image_validator import validate_image


def test_exif_orientation_applied_before_sending_to_model():
    img = Image.new("RGB", (400, 200), "white")
    exif = Image.Exif()
    exif[274] = 6  # needs 90 degree rotation -> portrait
    buf = io.BytesIO()
    img.save(buf, "JPEG", exif=exif)

    out = _prepare_for_model(validate_image(buf.getvalue()))

    assert Image.open(io.BytesIO(out)).size == (200, 400)

"""Encode the framebuffer orientations, then reuse the decoded frame for shutdown."""
from PIL import Image
from mod_boot import jpeg_size


def install(images, master):
    with Image.open(master) as source:
        assert source.size == (320, 480) and source.mode == 'RGB'
        boot = images / 'logo.jpg'
        rotated = images / 'logo180.jpg'
        shutdown = images / 'shutdown.png'
        for path, frame in [(boot, source), (rotated, source.transpose(Image.Transpose.ROTATE_180))]:
            frame.save(path, 'JPEG', quality=100, subsampling=0, optimize=True, progressive=False)
            assert jpeg_size(path.read_bytes()) == source.size
        with Image.open(boot) as decoded:
            decoded.save(shutdown, 'PNG', optimize=True)
        verify(images)
        return boot, rotated, shutdown


def verify(images):
    with Image.open(images / 'logo.jpg') as boot, Image.open(images / 'shutdown.png') as off, \
            Image.open(images / 'logo180.jpg') as reversed_boot:
        assert boot.mode == off.mode == reversed_boot.mode == 'RGB'
        assert boot.size == off.size == reversed_boot.size == (320, 480)
        assert boot.tobytes() == off.tobytes()
        for frame in (boot, reversed_boot.transpose(Image.Transpose.ROTATE_180)):
            x, y, right, bottom = frame.getbbox()
            assert 48 <= x < 70 and 180 <= y < 200 and 250 < right <= 272 and 300 < bottom <= 320
            assert frame.crop((0, 264, 320, 280)).getbbox() is None
        print('Splash OK: 153600 matching RGB pixels, pure black margins in both orientations')

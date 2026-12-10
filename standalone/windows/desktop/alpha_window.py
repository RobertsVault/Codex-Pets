"""Per-pixel alpha composition for Windows; never blend sprites against a key color."""
import ctypes as C
from ctypes import wintypes as W
from collections import OrderedDict
from pathlib import Path
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont
from layout import metrics

FONT_ASSETS=Path(__file__).resolve().parent/'assets/fonts'

def register_private_fonts():
    if os.name=='nt':
        gdi=C.WinDLL('gdi32',use_last_error=True)
        gdi.AddFontResourceExW.argtypes=[W.LPCWSTR,W.DWORD,C.c_void_p]
        for name in ('PetsCJK-Regular.ttf','PetsCJK-Bold.ttf'):
            file=FONT_ASSETS/name
            if file.is_file():gdi.AddFontResourceExW(str(file),0x10,None)
    folder=Path(os.environ.get('WINDIR',os.environ.get('SYSTEMROOT','/Windows')))/'Fonts'
    return 'Microsoft YaHei UI' if (folder/'msyh.ttc').is_file() else 'Pets CJK'


def clean_sprite(image):
    image = image.convert('RGBA').copy()
    # Discard nearly invisible background pixels before compositing.
    alpha = image.getchannel('A').point(lambda a: 0 if a < 32 else a)
    image.putalpha(alpha)
    return image


def premultiplied_bgra(image):
    r, g, b, a = image.split()
    return Image.merge('RGBA', (ImageChops.multiply(b, a),
        ImageChops.multiply(g, a), ImageChops.multiply(r, a), a)).tobytes()


class SIZE(C.Structure):
    _fields_ = [('cx', W.LONG), ('cy', W.LONG)]


class BLEND(C.Structure):
    _fields_ = [('op', C.c_ubyte), ('flags', C.c_ubyte),
                ('constant', C.c_ubyte), ('format', C.c_ubyte)]


class HEADER(C.Structure):
    _fields_ = [('size', W.DWORD), ('width', W.LONG), ('height', W.LONG),
        ('planes', W.WORD), ('bits', W.WORD), ('compression', W.DWORD),
        ('image_size', W.DWORD), ('xppm', W.LONG), ('yppm', W.LONG),
        ('used', W.DWORD), ('important', W.DWORD)]


class AlphaWindow:
    def __init__(self, root, scale=1.0, ui_scale=1.0):
        self.root = root
        self.cache = OrderedDict()
        self.cache_bytes = 0
        self.cache_limit = 32*1024*1024
        self.fonts = {}
        self.last_frame = None
        self.has_presented = False
        self.last_args = None
        self.user = C.WinDLL('user32', use_last_error=True)
        self.gdi = C.WinDLL('gdi32', use_last_error=True)
        self.user.GetAncestor.argtypes = [W.HWND, W.UINT]
        self.user.GetAncestor.restype = W.HWND
        self.user.GetWindowRect.argtypes = [W.HWND, C.POINTER(W.RECT)]
        self.user.GetWindowLongW.argtypes = [W.HWND, C.c_int]
        self.user.SetWindowLongW.argtypes = [W.HWND, C.c_int, W.LONG]
        self.user.GetDC.argtypes = [W.HWND]
        self.user.GetDC.restype = W.HDC
        self.user.ReleaseDC.argtypes = [W.HWND, W.HDC]
        self.gdi.CreateCompatibleDC.argtypes = [W.HDC]
        self.gdi.CreateCompatibleDC.restype = W.HDC
        self.gdi.CreateDIBSection.argtypes = [W.HDC, C.c_void_p, W.UINT,
            C.POINTER(C.c_void_p), W.HANDLE, W.DWORD]
        self.gdi.CreateDIBSection.restype = W.HBITMAP
        self.gdi.SelectObject.argtypes = [W.HDC, W.HANDLE]
        self.gdi.SelectObject.restype = W.HANDLE
        self.gdi.DeleteObject.argtypes = [W.HANDLE]
        self.gdi.DeleteDC.argtypes = [W.HDC]
        self.user.UpdateLayeredWindow.argtypes = [W.HWND, W.HDC,
            C.POINTER(W.POINT), C.POINTER(SIZE), W.HDC,
            C.POINTER(W.POINT), W.DWORD, C.POINTER(BLEND), W.DWORD]
        self.root.update_idletasks()
        self.hwnd = self.user.GetAncestor(root.winfo_id(), 2)
        style = self.user.GetWindowLongW(self.hwnd, -20)
        self.user.SetWindowLongW(self.hwnd, -20, style | 0x80000)
        self.screen = self.user.GetDC(None)
        self.dc = self.gdi.CreateCompatibleDC(self.screen)
        self.bitmap = None
        self.set_scale(scale,ui_scale)

    def set_scale(self, scale, ui_scale=1.0):
        if not isinstance(scale,(int,float)) or not 0.25 <= scale <= 12:
            raise ValueError('Unsupported display scale')
        width,height=metrics(scale,ui_scale)['size']
        header = HEADER(C.sizeof(HEADER), width, -height, 1, 32)
        bits = C.c_void_p()
        bitmap = self.gdi.CreateDIBSection(self.screen, C.byref(header), 0,
            C.byref(bits), None, 0)
        if not bitmap:
            raise C.WinError(C.get_last_error())
        previous = self.gdi.SelectObject(self.dc, bitmap)
        if self.bitmap:
            self.gdi.DeleteObject(self.bitmap)
        else:
            self.old = previous
        self.bitmap = bitmap
        self.bits = bits
        self.scale, self.width, self.height = scale, width, height
        self.ui_scale=ui_scale

    def font(self, size, bold=False):
        key = (size, bold)
        if key not in self.fonts:
            folder = Path(os.environ.get('WINDIR', os.environ.get('SYSTEMROOT', '/Windows'))) / 'Fonts'
            file=folder/('msyhbd.ttc' if bold else 'msyh.ttc')
            if not file.is_file():file=FONT_ASSETS/('PetsCJK-Bold.ttf' if bold else 'PetsCJK-Regular.ttf')
            self.fonts[key] = ImageFont.truetype(str(file), size)
        return self.fonts[key]

    def compose(self, photo, y, title, detail):
        key=(photo.info['frame_key'],round(self.scale,6))
        if key not in self.cache:
            sprite=clean_sprite(photo)
            if self.scale!=1:
                sprite=sprite.resize((round(sprite.width*self.scale),round(sprite.height*self.scale)),Image.Resampling.LANCZOS)
            self.cache[key]=sprite;self.cache_bytes+=sprite.width*sprite.height*4
            while self.cache_bytes>self.cache_limit and len(self.cache)>1:
                _,old=self.cache.popitem(last=False);self.cache_bytes-=old.width*old.height*4
        self.cache.move_to_end(key)
        scale = self.scale
        frame = Image.new('RGBA', (self.width, self.height))
        sprite = self.cache[key]
        frame.alpha_composite(sprite, (self.width//2 - sprite.width // 2, round(y * scale) - sprite.height // 2))
        draw = ImageDraw.Draw(frame)
        # Both text areas have fully transparent backgrounds.
        layout=metrics(self.scale,self.ui_scale)
        for text, cy, size, bold in ((title,layout['title_y'],16,True),(detail,layout['detail_y'],12,False)):
            if text:
                size = round(size * self.ui_scale)
                while size > round(9 * self.ui_scale) and draw.textlength(text, font=self.font(size, bold)) > self.width-24*self.ui_scale:
                    size -= 1
                draw.text((self.width/2,cy),text,font=self.font(size,bold),anchor='mm',fill='#543c30')
        self.last_frame = frame
        return frame

    def present(self, photo, y, title, detail):
        self.last_args = (photo, y, title, detail)
        frame = self.compose(photo, y, title, detail)
        raw = premultiplied_bgra(frame)
        C.memmove(self.bits, raw, len(raw))
        rectangle = W.RECT()
        if not self.user.GetWindowRect(self.hwnd, C.byref(rectangle)):
            raise C.WinError(C.get_last_error())
        position = W.POINT(rectangle.left, rectangle.top)
        origin = W.POINT(0, 0)
        size = SIZE(self.width, self.height)
        blend = BLEND(0, 0, 255, 1)
        if not self.user.UpdateLayeredWindow(self.hwnd, self.screen, C.byref(position),
                C.byref(size), self.dc, C.byref(origin), 0, C.byref(blend), 2):
            raise C.WinError(C.get_last_error())
        self.has_presented = True

    def close(self):
        self.gdi.SelectObject(self.dc, self.old)
        self.gdi.DeleteObject(self.bitmap)
        self.gdi.DeleteDC(self.dc)
        self.user.ReleaseDC(None, self.screen)

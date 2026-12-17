"""Post-processing of geographic POS solutions. Distances in metres."""
from math import floor, isfinite
from pathlib import Path
from osgeo import gdal
from . import vemos
from .ppp_frames import xyz, llh, transform, year_fraction, WGS84


def available(manager):
    # Check installation pointers here. Hash the selected files only at runtime.
    options = {}
    for key, item in manager.entries.items():
        if item['category'] != 'vertical':
            continue
        try:
            base = manager._base(key)
            name = (base / 'current').read_text('ascii')
            if not name.startswith('data-') or not name[5:].replace('_', '').isalnum():
                continue
            if all((base / name / f['name']).is_file() for f in item['files']):
                options[Path(item['files'][0]['name']).stem] = key
        except (OSError, ValueError):
            continue
    return options


class Grid:
    def __init__(self, path):
        self.ds = gdal.Open(str(path))
        if self.ds is None:
            raise ValueError(str(path))
        self.band = self.ds.GetRasterBand(1)
        self.inv = gdal.InvGeoTransform(self.ds.GetGeoTransform())
        self.width = self.ds.RasterXSize
        self.height = self.ds.RasterYSize
        self.wrap = abs(self.ds.GetGeoTransform()[1]*self.width - 360) < 1e-7
        self.last = self.values = None

    def sample(self, lat, lon):
        x, y = gdal.ApplyGeoTransform(self.inv, lon, lat)
        x, y = x - .5, y - .5
        if self.wrap:
            x %= self.width
        if not (0 <= y <= self.height-1 and (self.wrap or 0 <= x <= self.width-1)):
            return None
        i = floor(x) if self.wrap else min(floor(x), self.width-2)
        j = min(floor(y), self.height-2)
        if self.last != (i, j):
            if i+1 == self.width:
                a, b = [self.band.ReadAsArray(k,j,1,2).ravel() for k in (i,0)]
                values = (a[0], b[0], a[1], b[1])
            else:
                values = self.band.ReadAsArray(i,j,2,2).ravel()
            self.values = tuple(map(float, values))
            self.last = i, j
        dx, dy = x-i, y-j
        weights = ((1-dx)*(1-dy), dx*(1-dy), (1-dx)*dy, dx*dy)
        total = 0.
        for value, weight in zip(self.values, weights):
            if weight == 0:
                continue
            if not isfinite(value) or value == self.band.GetNoDataValue():
                return None
            total += weight * value
        return total * (self.band.GetScale() or 1.) + (self.band.GetOffset() or 0.)


def adjust(lat, lon, h, stamp, source, model, vertical, grids):
    epoch = year_fraction(stamp)
    attrs = dict(lat_pos=lat, lon_pos=lon, h_pos=h, epoch_pos=epoch, epoch_out=epoch,
                 frame_in=source, vel_model=model, alt_model=vertical)
    if source:
        lat, lon, h = llh(*transform(xyz(lat, lon, h, WGS84), source, 'SIRGAS2000', epoch))
    if model:
        speed = vemos.vemos(lat, lon, model)
        if speed is None:
            raise ValueError(model + ' / ' + str((lat,lon)))
        north, east = speed
        grid = getattr(vemos, model.lower())
        full = all(b in grid.get(a,{}) for a in (floor(lat),floor(lat)+1)
                   for b in (floor(lon),floor(lon)+1))
        dt = 2000.4 - epoch
        from math import radians, sin, cos
        p, l = radians(lat), radians(lon)
        vector = (-east*sin(l)-north*sin(p)*cos(l),
                  east*cos(l)-north*sin(p)*sin(l), north*cos(p))
        lat, lon, _ = llh(*(x+dt*v for x,v in zip(xyz(lat,lon,h),vector)))
        attrs.update(epoch_out=2000.4, vel_n=north, vel_e=east, dn_m=north*dt,
                     de_m=east*dt, vel_interp='bilinear' if full else 'nearest')
    attrs.update(lat=lat, lon=lon, h=h)
    if grids:
        offset = grids[0].sample(lat,lon)
        attrs['offset_m'] = offset
        if offset is not None:
            if vertical.lower().startswith('hgeohnor'):
                attrs['h_normal'] = h-offset
                attrs['sigma_mod'] = grids[1].sample(lat,lon)
            else:
                attrs['h_geoid'] = h-offset
    return attrs

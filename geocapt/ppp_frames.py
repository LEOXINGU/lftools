"""PPP frame operations in geocentric metres. Epoch changes are explicit."""
from datetime import datetime
from math import atan2, cos, degrees, floor, hypot, radians, sin, sqrt

FRAMES = ('Native', 'SIRGAS2000', 'ITRF2014')
SIRGAS_SOURCES = ('IGS20', 'IGb20', 'IGc20')
VELOCITIES = ('None', 'VEMOS2022', 'VEMOS2017', 'VEMOS2009')
GRS80 = 298.257222101
WGS84 = 298.257223563


def xyz(lat, lon, h, invf=GRS80):
    p, l = radians(lat), radians(lon)
    e2 = (2 - 1 / invf) / invf
    n = 6378137 / sqrt(1 - e2 * sin(p)**2)
    return ((n+h)*cos(p)*cos(l), (n+h)*cos(p)*sin(l), (n*(1-e2)+h)*sin(p))


def llh(x, y, z):
    e2 = (2 - 1 / GRS80) / GRS80
    radius = hypot(x, y)
    p = atan2(z, radius*(1-e2))
    for _ in range(8):
        n = 6378137 / sqrt(1 - e2 * sin(p)**2)
        p = atan2(z + e2*n*sin(p), radius)
    h = radius*cos(p) + z*sin(p) - 6378137*sqrt(1-e2*sin(p)**2)
    return degrees(p), degrees(atan2(y, x)), h


def year_fraction(t):
    jan = datetime(t.year, 1, 1)
    return t.year + (t-jan)/(datetime(t.year+1, 1, 1)-jan)


def shifted(point, model, epoch):
    from . import vemos
    lat, lon, h = llh(*point)
    grid = getattr(vemos, model.lower())
    i, j = floor(lat), floor(lon)
    # Do not use the legacy nearest-node fallback beyond the valid grid.
    if not all(b in grid.get(a, {}) for a in (i, i+1) for b in (j, j+1)):
        raise ValueError(model + ': no grid coverage')
    north, east = vemos.vemos(lat, lon, model)
    p, l = radians(lat), radians(lon)
    v = (-east*sin(l)-north*sin(p)*cos(l),
         east*cos(l)-north*sin(p)*sin(l), north*cos(p))
    return [x+(2000.4-epoch)*dx for x, dx in zip(point, v)], [east, north]


def transform(point, source, target, epoch):
    if target == 'SIRGAS2000' and source == 'IGS20' and epoch >= year_fraction(datetime(2022, 11, 27)):
        # IBGE-PPP parameters for the IGS20 realization declared by SP3.
        return [x*(1+0.69e-9)+d for x,d in zip(point, (-0.0048,-0.0019,-0.0069))]
    if target == 'SIRGAS2000' and source == 'IGb20' and epoch >= year_fraction(datetime(2025, 2, 2)):
        # IBGE-PPP, effective 2025-02-02. cm -> m, ppb -> dimensionless.
        return [x*(1+0.78e-9)+d for x,d in zip(point, (-0.0045,-0.0016,-0.0072))]
    if target == 'SIRGAS2000' and source == 'IGc20' and epoch >= year_fraction(datetime(2026, 1, 11)):
        # IBGE-PPP, effective 2026-01-11. cm -> m, ppb -> dimensionless.
        return [x*(1+0.75e-9)+d for x,d in zip(point, (-0.0054,-0.0017,-0.0071))]
    if target == 'ITRF2014' and source in ('IGS20', 'IGb20', 'IGc20'):
        # Inverse EPSG:9991, source aligned to ITRF2020.
        dt = epoch-2015
        delta = (0.0014, 0.0009+dt*0.0001, -0.0014-dt*0.0002)
        return [(x-d)/(1+0.42e-9) for x,d in zip(point, delta)]
    raise ValueError('{} → {}: unsupported frame or epoch'.format(source, target))


def sp3_frame(path):
    with path.open('rb') as stream:
        name = stream.readline(120)[46:51].decode('ascii').strip()
    return name or 'unknown'


def coordinates(native, source, target, model, stamp):
    epoch = year_fraction(stamp)
    point = xyz(*native, invf=WGS84)
    result = dict(source=source, observation_epoch=epoch, native_llh=native,
                  native_xyz=point, frame=source, epoch=epoch, llh=native,
                  xyz=point, velocity_model='None')
    if target == 'Native':
        return result
    point = transform(point, source, target, epoch)
    result.update(frame=target, observation_xyz=point, observation_llh=llh(*point))
    if target == 'SIRGAS2000' and model != 'None':
        point, velocity = shifted(point, model, epoch)
        result.update(epoch=2000.4, velocity_model=model, velocity_en_m_year=velocity)
    result.update(xyz=point, llh=llh(*point))
    return result

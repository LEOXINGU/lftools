"""geomag package
by Christopher Weiss cmweiss@gmail.com

Adapted from the geomagc software and World Magnetic Model of the NOAA
Satellite and Information Service, National Geophysical Data Center
http://www.ngdc.noaa.gov/geomag/WMM/DoDWMM.shtml

Suggestions for improvements are appreciated.

"""
from datetime import date
from threading import local

from . import geomag

_state = local()


def installed(day):
    try:
        model_for(day)
        return True
    except (OSError, ValueError):
        return False


def model_for(day):
    """Resolve the verified installation for this date, never extrapolate."""
    from qgis.core import QgsApplication
    from lftools.geocapt.resource_manager import ResourceManager
    from lftools.translations.translate import translate
    lang = QgsApplication.locale()[:2]
    if not 2020 <= day.year < 2030:
        raise ValueError(translate(('WMM supports dates from 2020 through 2029.',
                                    'O WMM aceita datas de 2020 a 2029.'), lang))
    epoch = 2020 if day.year < 2025 else 2025
    key = 'wmm' + str(epoch)
    manager = ResourceManager(QgsApplication.qgisSettingsDirPath())
    paths = manager.locate(key)
    if not paths:
        msg = translate(('Install or reinstall {} in GNSS > Download and install resources.',
                         'Instale ou reinstale {} em GNSS > Download e instalação de recursos.'), lang)
        raise ValueError(msg.format(key.upper()))
    # The polynomial workspace is mutable. Do not share it across QGIS threads.
    if getattr(_state, 'path', None) != paths[0]:
        model = geomag.GeoMag(paths[0])
        if model.epoch != epoch:
            raise ValueError(key.upper())
        _state.model, _state.path = model, paths[0]
    return _state.model


def declination(dlat, dlon, h=0, time=None):
    """East-positive declination in degrees. Legacy height argument is in feet."""
    day = time or date.today()
    return model_for(day).GeoMag(dlat, dlon, h, day).dec


def annual_change(model, lat, lon, day):
    """One-year difference within the same model, including leap days."""
    from calendar import monthrange
    step = -1 if day.year == model.epoch + 4 else 1
    year = day.year + step
    other = day.replace(year=year, day=min(day.day, monthrange(year, day.month)[1]))
    dec = model.GeoMag(lat, lon, 0, day).dec
    delta = (model.GeoMag(lat, lon, 0, other).dec - dec) * step
    return dec, (delta + 180) % 360 - 180


def mag_heading(hdg, *args, **kargs):
    """Calculates the magnetic heading from a true heading.
    hdg = true heading in degrees
    All other parameters are the same as declination.
    """
    dec = declination(*args, **kargs)
    return (hdg - dec + 360.0) % 360

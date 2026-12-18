"""Offline GNSS report for geographic RTKLIB and IBGE-PPP solutions."""
from collections import Counter, namedtuple
from datetime import datetime, timedelta
from hashlib import sha256
from html import escape
from math import copysign, isfinite, hypot, cos, sin, radians, sqrt
from statistics import median
import json
from osgeo import osr
from .imgs import lftools_logo
from .pos_models import adjust
from .ppp_frames import SIRGAS_SOURCES
from .pos_frame import canonical, static_matches
from .resource_manager import Cancelled

Row = namedtuple('Row', 'time lat lon h q ns n e u')


def angle(parts):
    d, m, s = map(float, parts)
    return copysign(abs(d)+m/60+s/3600, d)


def read_pos(path, cancel, t=lambda en, pt: en):
    rows, head, digest = [], {}, sha256()
    dms = None
    with path.open('rb') as stream:
        for line, raw in enumerate(stream, 1):
            if line % 500 == 0 and cancel():
                raise Cancelled()
            digest.update(raw)
            text = raw.decode('utf-8', 'replace').strip().lstrip('\ufeff')
            if not text:
                continue
            if text.startswith('%'):
                k, sep, v = text[1:].partition(':')
                if sep:
                    key = k.lower().strip()
                    if key in ('frame', 'reference frame', 'coordinate frame'):
                        key = 'frame'
                        if canonical(head.get(key)) and canonical(head[key]) != canonical(v):
                            raise ValueError(t('Conflicting source frames.', 'Referenciais de origem conflitantes.'))
                    head[key] = v.strip()
                low = text.lower()
                if any(tag in low for tag in ('x-ecef', 'e-baseline', 'orthometric','/msl')):
                    raise ValueError('POS: latitude / longitude / h')
                if 'latitude(' in low:
                    dms = 'latitude(deg)' not in low
                    head['time'] = text[1:].split()[0]
                continue
            if text.startswith('DIR FRAME') or text.startswith('FWD '):
                head['ibge'] = True
            a = text.split()
            if not head.get('ibge') and not text[0].isdigit():
                continue
            try:
                if head.get('ibge'):
                    if a[0] != 'FWD':
                        continue
                    date, clock = a[4:6]
                    head['frame'] = a[1]
                    values = angle(a[20:23]), angle(a[23:26]), float(a[26]), '6', int(a[6]), *map(float,a[15:18])
                else:
                    date, clock = a[:2]
                    if dms or (dms is None and len(a)>=19):
                        lat, lon, i = angle(a[2:5]), angle(a[5:8]), 8
                    else:
                        lat, lon, i = float(a[2]), float(a[3]), 4
                    values = lat, lon, float(a[i]), a[i+1], int(a[i+2]), *map(float,a[i+3:i+6])
                hh, mm, ss = clock.split(':')
                stamp = datetime.strptime(date.replace('/','-'),'%Y-%m-%d') + timedelta(hours=int(hh),minutes=int(mm),seconds=float(ss))
                r = Row(stamp, *values)
                if min(r.n,r.e,r.u,r.ns)<0 or abs(r.lat)>90 or abs(r.lon)>180 or not all(map(isfinite, (*r[1:4], *r[5:]))):
                    raise ValueError()
                rows.append(r)
            except (ValueError, IndexError, TypeError, OverflowError) as err:
                raise ValueError(f'{path.name} · POS #{line}') from err
    if not rows:
        raise ValueError('POS ∅')
    return rows, head, digest.hexdigest()


def detect(head):
    mode = head.get('pos mode','').lower()
    if 'kinematic' in mode or 'moving' in mode or 'static-start' in mode:
        return 3 if 'ppp' in mode else 4
    if 'static' in mode:
        return 1 if 'ppp' in mode else 2
    return 0


def session(path, manual, cancel, warn, t):
    rows, head, digest = read_pos(path, cancel, t)
    meta, fixed = {}, None
    candidates = [manual] if manual else [path.parent / 'processing/report.json', path.with_name('report.json')]
    for file in candidates:
        if not file.is_file() and not manual:
            continue
        try:
            data = json.loads(file.read_bytes())
            coords = data['coordinates']
            llh = coords['native_llh']
            checksum = data['pos_sha256']
            if not isinstance(llh,list) or len(llh)!=3 or not all(isfinite(x) for x in llh):
                raise ValueError()
            if not isinstance(data.get('products',{}),dict) or not isinstance(data.get('signals',{}),dict):
                raise ValueError()
            if not all(isinstance(product,dict) for product in data.get('products',{}).values()):
                raise ValueError()
            if digest == checksum and path.name.lower() != 'static.pos':
                other = path.with_name('static.pos')
                if other.is_file() and other != path:
                    try:
                        matches, _, other_hash = read_pos(other,cancel)
                    except (ValueError,OSError):
                        matches=[]
                    if len(matches)==1 and static_matches(other, data, other_hash):
                        fixed = matches[0]
            elif len(rows)==1 and static_matches(path, data, digest):
                fixed = rows[0]
                series = path.with_name('solution.pos')
                if series.is_file() and series != path:
                    try:
                        points, _, h = read_pos(series,cancel)
                    except (ValueError,OSError):
                        h=None
                    if h == checksum:
                        rows = points
            else:
                raise ValueError()
            meta = data
            break
        except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError):
            msg = t('The report.json file is invalid or belongs to a different session.', 'report.json inválido ou incompatível')
            if manual:
                raise ValueError(msg)
            warn(msg)
    return sorted(rows,key=lambda r:r.time), head, meta, fixed


def utm(lat,lon,frame):
    if not -80 <= lat <= 84:
        return '—', '—', '—'
    zone = min(60, int((lon+180)//6)+1)
    crs = osr.SpatialReference()
    if frame == 'SIRGAS2000':
        crs.ImportFromEPSG(4674)
    else:
        crs.SetWellKnownGeogCS('WGS84')
    crs.SetUTM(zone, lat>=0)
    geo = crs.CloneGeogCS()
    geo.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    e,n,_ = osr.CoordinateTransformation(geo,crs).TransformPoint(lon,lat)
    return f'{zone}{"N" if lat>=0 else "S"}', f'{e:.3f}', f'{n:.3f}'


def ibge_precision(path, first, last):
    """Use the static summary only when its station file and session match."""
    try:
        data = dict(line.split(None, 1) for line in path.with_suffix('.txt').read_text(
            encoding='latin1').splitlines() if len(line.split(None, 1)) == 2)
        if data['MODO'].strip() != 'ESTATICO' or data['RINEX'].strip().casefold() != path.stem.casefold():
            return None
        for key, stamp in [('INICIO',first.time), ('FIM',last.time)]:
            if datetime.strptime(data[key].strip().replace(',', '.'), '%Y/%m/%d %H:%M:%S.%f') != stamp:
                return None
        values = tuple(float(data[k].split()[0].replace(',', '.')) for k in ('SLAT','SLON','SHGEO'))
        if all(isfinite(v) and v>=0 for v in values):
            return values
    except (KeyError, ValueError, OSError, IndexError):
        pass
    return None


def epoch_table(observed, reduced, frame, lang, t, precision95, ibge):
    def local(value):
        return value.replace('.', ',') if lang in ('pt','es') else value

    headers = [t('Epoch','Época'), t('Latitude','Latitude'), t('Longitude','Longitude'),
               'h (m)', t('Zone','Fuso'), 'UTM E (m)', 'UTM N (m)']
    result = ['<div class="scroll"><table class="epochs"><thead><tr>',
              ''.join(f'<th scope="col">{esc(x)}</th>' for x in headers), '</tr></thead><tbody>']
    for position in (observed, reduced):
        if position is None:
            continue
        lat, lon = position['lat'], position['lon']
        zone, e, n = utm(lat,lon,frame)
        label = t('Survey epoch','Levantamento') if position is observed else t('Reference epoch','Referência')
        year = f"{position['epoch_pos']:.5f}" if position is observed else '2000.4'
        result.append(f'<tr><th scope="row">{esc(label)}<small>{local(year)}</small></th>')
        for angle in (lat,lon):
            result.append(f'<td>{local(dms(angle))}<small>{local(f"{angle:.9f}°")}</small></td>')
        for value in (f"{position['h']:.4f}",zone,e,n):
            result.append(f'<td>{local(value)}</td>')
        result.append('</tr>')
    if precision95 is not None:
        label = t('95% precision','Precisão 95%')
        origin = 'IBGE · TXT' if ibge else 'POS'
        result.append(f'<tr class="p95"><th scope="row">{esc(label)}<small>{origin} (m)</small></th>')
        for value in precision95:
            number = local(f'{value:.3f}' if ibge else f'{value:.4f}')
            result.append(f'<td>±{number}</td>')
        result.append('<td>—</td><td>—</td><td>—</td></tr>')
    return ''.join(result)+'</tbody></table></div>'


def dms(a):
    m,s = divmod(round(abs(a)*3600,5),60)
    d,m = divmod(int(m),60)
    return f'{"−" if a<0 else ""}{d}° {m:02}′ {s:08.5f}″'


def esc(x):
    return escape(str(x))


def table(*pairs):
    return '<table>'+''.join(f'<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>' for k,v in pairs if v is not None and v!='')+'</table>'


def graph(title, x, y, route=False, gaps=(), lang="en"):
    def tick(value):
        text = format(value, ".4g")
        return text.replace(".", ",") if lang == "es" else text
    lo,hi = min(y),max(y)
    left,right = min(x),max(x)
    dx,dy = right-left,hi-lo
    sx,sy = 584/(dx or 1),112/(dy or max(abs(lo)*.2, .001))
    if route:
        sx=sy=min(584/(dx or 1e-10),112/(dy or 1e-10))
    stride = max(1,len(x)//1200)
    ids = set([0,len(x)-1])
    for i in range(0,len(x),stride):
        block=range(i,min(i+stride,len(x)))
        ids.update((min(block,key=y.__getitem__),max(block,key=y.__getitem__)))
        if route:
            ids.update((min(block,key=x.__getitem__),max(block,key=x.__getitem__)))
    for index in gaps:
        ids.update((index-1,index))
    points=[(368+(x[i]-left-dx/2)*sx,72-(y[i]-lo-dy/2)*sy) for i in sorted(ids)]
    line=' '.join(('M' if i==0 or i in gaps else 'L')+f'{a:.2f},{b:.2f}'
                  for i,(a,b) in zip(sorted(ids),points))
    svg='<svg viewBox="0 0 700 162" role="img">'
    for j in range(3):
        v=16+j*56
        svg+=f'<path d="M76 {v}H660" stroke="#E8EEFB"/><text x="70" y="{v+4}" text-anchor="end">{tick((hi+lo)/2+(72-v)/sy)}</text>'
    svg+=f'<path d="{line}" stroke="#0439B2" stroke-width="1.6" fill="none"/>'
    for (a,b),color in zip((points[0],points[-1]),('#FAD463','#0439B2')):
        svg+=f'<circle cx="{a}" cy="{b}" r="4" fill="{color}" stroke="#0B1B4D"/>'
    for j in range(5):
        svg+=f'<text x="{76+146*j}" y="151" text-anchor="middle">{tick((right+left)/2+(j-2)*146/sx)}</text>'
    return '<figure><b>'+esc(title)+'</b>'+svg+'</svg></figure>'


CSS = """
*{box-sizing:border-box}body{margin:0;background:#E8EEFB;color:#0B1B4D;font:14px/1.45 Arial,sans-serif}
main{max-width:900px;margin:22px auto;background:white;padding:38px 50px;border-top:6px solid #0439B2}
header{display:flex;align-items:center;gap:18px;border-bottom:3px solid #FAD463;padding-bottom:15px}
img{width:66px;max-height:70px;object-fit:contain}h1{font-size:25px;line-height:1.15;margin:4px 0;color:#0439B2}
small{font-weight:bold;letter-spacing:1px}h2{font-size:17px;color:#0439B2;margin:20px 0 7px;break-after:avoid}
table{border-collapse:collapse;width:100%;table-layout:fixed}th,td{padding:5px 10px;text-align:left;border-bottom:1px solid #E8EEFB;overflow-wrap:anywhere}
th{width:33%;font-weight:normal;color:#233CAD}td{font-variant-numeric:tabular-nums}tr:nth-child(odd){background:#E8EEFB66}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:16px 0}
.cards div{padding:12px;background:#E8EEFB;border-radius:5px}.cards b{display:block;font-size:19px;color:#0439B2}
figure{margin:10px 0 0;padding:10px;border:1px solid #E8EEFB;break-inside:avoid}svg{display:block;width:100%;fill:#0B1B4D;font:12px Arial}
p,footer{font-size:13px}p{padding-left:10px;border-left:3px solid #FAD463}footer{margin-top:20px;border-top:1px solid #0439B2;padding-top:9px}
.scroll{overflow-x:auto}.epochs{table-layout:auto;margin:6px 0;font-size:13px}
.epochs th,.epochs td{width:auto;padding:7px 5px;white-space:nowrap;text-align:right}
.epochs th:first-child{text-align:left}.epochs thead th{background:#0439B2;color:white;font-weight:bold}
.epochs .p95{font-weight:bold;color:#0439B2;border-top:2px solid #FAD463}
.epochs small{display:block;font-weight:normal;letter-spacing:0;color:#233CAD;font-size:90%}
@media print{.scroll{overflow:visible}.epochs{font-size:8.5pt}.epochs td,.epochs th{padding:5px 3px}}
@media(max-width:600px){main{padding:14px;margin:0}.cards{grid-template-columns:1fr}h1{font-size:19px}th{width:40%}}
@page{size:A4;margin:14mm}
@media print{body{background:white;font-size:10pt;print-color-adjust:exact}main{margin:0;padding:0;max-width:none}
p{margin:6px 0}.cards div{padding:8px}th,td{padding:2px 7px}h2{margin:12px 0 4px}tr,.cards,section{break-inside:avoid}.plots{break-before:page}figure{padding:5px;margin-top:6px}svg{max-height:36mm}footer{margin-top:8px;padding-top:4px}}
"""


def build(path, manual, mode, source, model, vertical, grids, precision, name, lang, t, feedback):
    cancel = feedback.isCanceled
    rows, head, meta, fixed = session(path,manual,cancel,feedback.pushWarning,t)
    feedback.setProgress(20)
    auto = detect(head)
    if not mode:
        mode = auto
    elif auto and mode != auto:
        feedback.pushWarning(t('The selected mode overrides the mode in the POS header.','Modo manual substitui o cabeçalho'))
    if not mode:
        raise ValueError(t('Select the positioning mode. The POS header does not specify it.',
                           'Selecione o modo de posicionamento. O POS não o informa.'))
    moving = mode>=3
    if head.get('ibge') and mode not in (1,3):
        raise ValueError('IBGE-PPP · PPP')
    method = ('PPP' if mode in (1,3) else t('Relative','Relativo') if mode in (2,4) else 'GNSS')
    label = method+' · '+(t('Kinematic','Cinemático') if moving else t('Static','Estático'))
    frames = {canonical(head.get(key)) for key in ('frame', 'reference frame', 'coordinate frame')}
    frames.add(canonical(meta.get('coordinates',{}).get('source')))
    frames.discard(None)
    if len(frames) > 1:
        raise ValueError(t('Conflicting source frames.', 'Referenciais de origem conflitantes.'))
    frame = next(iter(frames), None)
    if source == 'auto':
        source = frame if frame in SIRGAS_SOURCES and (model or (vertical and not vertical.startswith('EGM'))) else None
    if source == 'SIRGAS2000':
        if frame and frame!='SIRGAS2000':
            raise ValueError(str(frame)+' ≠ SIRGAS2000')
        frame, source = 'SIRGAS2000', None
    if source and frame and frame!=source:
        raise ValueError(str(frame)+' ≠ '+source)
    if not source and frame!='SIRGAS2000' and (model or (vertical and not vertical.startswith('EGM'))):
        raise ValueError(t('Confirm the input frame before applying Brazilian models.',
                           'Confirme o referencial de entrada para aplicar os modelos brasileiros.'))
    if precision is not None and (precision<0 or not isfinite(precision)):
        raise ValueError('σ ≥ 0')
    if precision is not None and not vertical:
        raise ValueError(t('Select a height model','Selecione um modelo altimétrico'))
    ref = source or frame or t('Unspecified','Não informado')
    output_frame = 'SIRGAS2000' if source else ref
    selected = rows if moving else [fixed or rows[-1]]
    points=[]
    for i,r in enumerate(selected):
        if i%250==0:
            if cancel():
                raise Cancelled()
            feedback.setProgress(20+65*i/len(selected))
        try:
            a=adjust(r.lat,r.lon,r.h,r.time,source,model,vertical,grids)
        except ValueError as exc:
            raise ValueError(t('Check frame, epoch and model coverage','Verifique o referencial, a época e a cobertura do modelo')+' · '+str(exc)) from exc
        points.append(a)
    first,last = rows[0],rows[-1]
    minutes=[(r.time-first.time).total_seconds()/60 for r in rows]
    steps=[(b.time-a.time).total_seconds() for a,b in zip(rows,rows[1:])]
    step=median(steps) if steps else None
    title=t('GNSS processing report','Relatório de processamento GNSS')
    html = ['<!doctype html><html lang="'+lang+'"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(title)+'</title><style>'+CSS+'</style><body><main>',
            '<header><img alt="LFTools" src="data:image/png;base64,'+lftools_logo+'"><div><small>LFTOOLS &nbsp; / &nbsp; '+esc(label.upper())+'</small><h1>'+esc(title)+'</h1>'+esc(name or meta.get('obs') or path.name)+'</div></header>']
    def section(heading,*pairs):
        html.append('<section><h2>'+esc(heading)+'</h2>'+table(*pairs)+'</section>')
    def note(value):
        html.append('<p>'+esc(value)+'</p>')
    def decimal(text):
        return text.replace('.', ',').replace('°, ', '°; ').replace('%', ' %') if lang=='es' else text

    def span(values, digits=4):
        seq=[v for v in values if v is not None]
        if not seq:
            return '—'
        fmt=lambda v:decimal(f'{v:.{digits}f}')
        return fmt(min(seq))+' – '+fmt(max(seq)) if moving else fmt(seq[0])
    cards=[(t('Epochs','Épocas'),len(rows)),(t('Session duration','Duração da série'),last.time-first.time),
           (t('Satellites · min–max','Satélites · mín–máx'),f'{min(r.ns for r in rows)} – {max(r.ns for r in rows)}')]
    html.append('<div class="cards">'+''.join(f'<div>{esc(k)}<b>{esc(v)}</b></div>' for k,v in cards)+'</div>')
    quality={'1':'FIX','2':'FLOAT','3':'SBAS','4':'DGPS','5':'SINGLE','6':'PPP'}
    counts=Counter(r.q for r in rows)
    section(t('Processing summary','Sumário do processamento'),
            ('POS',path.name+(' + solution.pos' if fixed and path.name=='static.pos' and len(rows)>1 else '')+(' + report.json' if meta else '')),
            (t('Positioning','Posicionamento'),label),
            (t('Software','Programa'),meta.get('engine') or head.get('program') or ('IBGE-PPP' if head.get('ibge') else None)),
            (t('Observation period','Série')+' · '+head.get('time',''),f'{first.time} — {last.time}'),
            (t('Median epoch interval','Intervalo mediano'),decimal(f'{step:g} s') if steps else None),
            (t('Solutions','Soluções'),' · '.join(decimal(f'{quality.get(q,q)} {n} ({100*n/len(rows):.1f}%)') for q,n in sorted(counts.items()))),
            (t('Input reference frame','Referencial de entrada'),ref))
    if moving:
        section(t('Trajectory','Trajetória'),
                (t('Output coordinate frame','Referencial de saída'),output_frame),
                (t('Start · lat, lon','Início · lat, lon'),decimal(f"{points[0]['lat']:.9f}°, {points[0]['lon']:.9f}°")),
                (t('End · lat, lon','Fim · lat, lon'),decimal(f"{points[-1]['lat']:.9f}°, {points[-1]['lon']:.9f}°")),
                ('h (m)',span(a['h'] for a in points)),
                (t('Gaps > 1.5 × median interval','Lacunas > 1,5 × mediana'),sum(s>1.5*step for s in steps) if step else None),
                (t('Longest epoch interval','Maior intervalo'),decimal(f'{max(steps):g} s') if steps else None),
                ('σ N / E / U (m) · '+t('median','mediana'),' / '.join(decimal(f'{median(getattr(r,k) for r in rows):.4f}') for k in 'neu')))
    else:
        a=points[0]
        r=selected[0]
        kind='static.pos' if fixed else t('Last epoch','Última época') if len(rows)>1 else t('Single epoch','Época única')
        observed = adjust(r.lat,r.lon,r.h,r.time,source,None,None,[]) if model else a
        heading = t('Station coordinates','Coordenadas da estação')
        html.append(f'<section><h2>{esc(heading)} · {esc(output_frame)}</h2>')
        html.append(table((t('Selected solution','Solução selecionada'),f'{kind} · {r.time} · {quality.get(r.q,r.q)}'),
                          (f'POS · {ref}',decimal(f'{r.lat:.9f}°, {r.lon:.9f}° · h {r.h:.4f} m')) if source else ('',None)))
        ibge = bool(head.get('ibge'))
        precision95 = ibge_precision(path, first, last) if ibge else tuple(1.96*v for v in (r.n,r.e,r.u))
        html.append(epoch_table(observed, a if model else None, output_frame, lang, t, precision95, ibge))
        html.append(table(('σ N / E / U · POS',decimal(f'{r.n:.4f} / {r.e:.4f} / {r.u:.4f} m')))+'</section>')
        if not ibge:
            note(t('The 95% interval for each component (N, E, U) is ±1.96σ at the survey epoch, assuming normally distributed errors. It excludes uncertainties in the reference frame and velocity model.',
                   '95% por componente (N, E, U), assumindo erros normais, ±1,96σ na época do levantamento. Não inclui incertezas do referencial nem do modelo de velocidades.'))
        elif precision95 is not None:
            note(t('The 95% intervals in the IBGE static TXT summary apply to the entire session, not just the last POS epoch.',
                   'Os valores de 95% vêm do resumo estático TXT do IBGE e se referem à sessão, não à última época do POS.'))
        else:
            note(t('The 95% intervals require the IBGE static TXT summary for this session.',
                   'Precisão a 95% indisponível sem o TXT estático correspondente do IBGE.'))
        if not fixed and len(rows)>1:
            note(t('The last epoch is not a combined static estimate.', 'A última época não representa uma estimativa estática combinada.'))
    valid=[a for a in points if a.get('offset_m') is not None]
    normal=vertical and vertical.lower().startswith('hgeohnor')
    sigma=[precision if precision is not None else a.get('sigma_mod') for a in valid]
    pairs=[(t('Ellipsoidal height','Altitude geométrica').capitalize()+' h (m)',span(a['h'] for a in points))]
    if model:
        pairs.extend([('VEMOS',model+(' → 2000.4' if lang=='en' else ' → 2000,4')),('ΔN / ΔE (m)',span(a['dn_m'] for a in points)+' / '+span(a['de_m'] for a in points))])
    if vertical:
        pairs.extend([(t('Height model','Modelo altimétrico'),vertical+f' · {len(valid)}/{len(points)}'),
                      (t('Conversion factor','Fator de conversão')+' (m)',span(a['offset_m'] for a in valid)),
                      ((t('Normal height','Altitude normal') if normal else t('Height above the geoid','Altitude referida ao geoide'))+' (m)',span(a['h_normal' if normal else 'h_geoid'] for a in valid)),
                      ('σ '+t('model','modelo')+' (m) · '+('manual' if precision is not None else t('grid','grade')),span(sigma))])
        if not moving and valid and sigma[0] is not None:
            pairs.append(('σ H (m) · √(σU² + σmod²)',decimal(f'{hypot(r.u,sigma[0]):.4f}')))
    section(t('Corrections and heights','Correções e altitudes')+(' · min–max' if moving else ''),*pairs)
    if any(a.get('vel_interp')=='nearest' for a in points):
        note(t('The nearest VEMOS node was used where grid cells were incomplete.','Foi usado o nó VEMOS mais próximo nas células incompletas.'))
    if vertical and len(valid)<len(points):
        note(t('Derived heights are unavailable outside the grid coverage area.','Sem altitude derivada fora da grade válida.'))
    note(t('The POS standard deviations describe internal precision. The combined uncertainty assumes independent errors.',
           'Os desvios do POS indicam precisão interna. A incerteza combinada pressupõe erros independentes.'))

    if len(rows)>1:
        gaps={i for i,s in enumerate(steps,1) if step and s>1.5*step}
        def plot(*args):
            return graph(*args,gaps=gaps,lang=lang)
        html.append('<div class="plots"><h2>'+esc(t('Epoch analysis','Análise das épocas'))+'</h2>')
        origin=points[0] if moving else dict(lat=r.lat,lon=r.lon)
        p=radians(origin['lat'])
        w=sqrt(1-0.00669437999*sin(p)**2)
        east=[radians(((q['lon']-origin['lon']+180)%360)-180)*6378137*cos(p)/w for q in points] if moving else []
        if moving:
            north=[radians(q['lat']-origin['lat'])*6335439.327/w**3 for q in points]
            html.append(plot(t('Local track · east / north (m)','Trajetória local · leste / norte (m)'),east,north,True))
            note(t('Approximate local projection. Yellow marks the start, blue the end.','Projeção local aproximada. Amarelo indica o início e azul, o fim.'))
            html.append(plot('h (m) · min',minutes,[a['h'] for a in points]))
        else:
            dist=[hypot(radians(q.lat-r.lat)*6335439.327/w**3,radians(q.lon-r.lon)*6378137*cos(p)/w) for q in rows]
            html.append(plot(t('Horizontal deviation from selected position','Distância horizontal à solução selecionada')+' (m) · min',minutes,dist))
            html.append(plot('Δh (m) · min',minutes,[q.h-r.h for q in rows]))
        html.append(plot('√(σN² + σE²) (m) · min',minutes,[hypot(q.n,q.e) for q in rows]))
        html.append(plot('σ U (m) · min',minutes,[q.u for q in rows]))
        html.append(plot(t('Satellites','Satélites')+' · min',minutes,[q.ns for q in rows]))
        html.append('</div>')
    # Preserve identifiers, file names and unknown RTKLIB options verbatim.
    options = {
        'combined-phase reset': t('Combined with phase reset','Combinado com reinicialização de fase'),
        'combined': t('Combined filter','Filtro combinado'),
        'forward': t('Forward filter','Filtro direto'),
        'backward': t('Backward filter','Filtro inverso'),
        'iono-free lc': t('Ionosphere-free linear combination','Combinação linear livre da ionosfera'),
        'estimate ztd': t('Estimated zenith total delay (ZTD)','Atraso zenital total estimado (ZTD)'),
        'estimate ztd+grad': t('Estimated ZTD and gradients','ZTD e gradientes estimados'),
        'precise': t('Precise ephemerides','Efemérides precisas'),
        'broadcast': t('Broadcast ephemerides','Efemérides transmitidas'),
        'off': t('Disabled correction','Correção desativada'),
    }
    def setting(key, fallback=None):
        raw = head.get(key) or fallback
        return options.get(str(raw).lower(), raw)

    details=[('OBS',meta.get('obs')),('GNSS',head.get('navi sys') or meta.get('systems')),
             (t('Frequencies','Frequências'),head.get('freqs') or meta.get('signals',{}).get('pair')),
             (t('GNSS filter','Filtro'),setting('solution',meta.get('solution'))),
             (t('Elevation mask','Máscara de elevação'),decimal(head.get('elev mask','').replace(' deg','°'))),
             (t('Ionosphere','Ionosfera'),setting('ionos opt')),
             (t('Troposphere','Troposfera'),setting('tropo opt',meta.get('troposphere'))),
             (t('Ephemerides','Efemérides'),setting('ephemeris')),
             (t('Antenna','Antena'),meta.get('antenna') or head.get('antenna1')),
             ('H / E / N (m)', decimal(' / '.join(map(str,meta['hen']))) if meta.get('hen') else None)]
    for key,item in meta.get('products',{}).items():
        details.append((key.upper(),str(item.get('source','')).split('?')[0].split('/')[-1]))
    if any(v for k,v in details):
        section(t('Processing settings and products','Configurações e produtos'),*details)
    if meta.get('receiver_antex_requested') and not meta.get('receiver_antex_match'):
        note(t('No matching ANTEX calibration was found for the receiver antenna.','Sem calibração ANTEX correspondente à antena do receptor.'))
    html.append('<footer>LFTools · QGIS &nbsp; / &nbsp; '+esc(label)+' &nbsp; / &nbsp; '+datetime.now().strftime('%Y-%m-%d %H:%M')+'</footer></main></body></html>')
    return ''.join(html)


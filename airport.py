import os
import math
import matplotlib.pyplot as plt

class Airport:
    def __init__(self, code, lat, lon):
        if code is None:
            code = ""
        self.code = str(code).strip().upper()
        self.lat = float(lat)
        self.lon = float(lon)
        self.Schengen = False


_SCHENGEN_PREFIXES = [
    'LO','EB','LK','LC','EK','EE','EF','LF','ED','LG','EH','LH',
    'BI','LI','EV','EY','EL','LM','EN','EP','LP','LZ','LJ','LE','ES','LS'
]

def IsSchengenAirport(code):
    if not code:
        return False
    c = str(code).strip().upper()
    if len(c) < 2:
        return False
    prefix = c[0:2]
    for p in _SCHENGEN_PREFIXES:
        if p == prefix:
            return True
    return False

def SetSchengen(aeroport):
    if aeroport is None:
        return
    aeroport.Schengen = IsSchengenAirport(aeroport.code)

def PrintAirport(aeroport):
    if aeroport is None:
        print("Aeroport buit")
        return
    print("Codi ICAO:", aeroport.code)
    print("Latitud: {:.6f}".format(aeroport.lat))
    print("Longitud: {:.6f}".format(aeroport.lon))
    print("Schengen:", aeroport.Schengen)


def _dms_str_a_decimal(dms_str):
    if not dms_str or len(dms_str) < 2:
        raise ValueError("Format DMS invàlid")
    hemi = dms_str[0].upper()
    nums = dms_str[1:]
    if len(nums) == 6:
        deg = int(nums[0:2])
        minu = int(nums[2:4])
        sec = int(nums[4:6])
    elif len(nums) == 7:
        deg = int(nums[0:3])
        minu = int(nums[3:5])
        sec = int(nums[5:7])
    else:
        if len(nums) > 6:
            deg = int(nums[0:3])
            minu = int(nums[3:5])
            sec = int(nums[5:7])
        else:
            deg = int(nums[0:2])
            minu = int(nums[2:4])
            sec = int(nums[4:6])
    decimal = deg + minu / 60.0 + sec / 3600.0
    if hemi == 'S' or hemi == 'W':
        decimal = -decimal
    return decimal

def _decimal_a_dms_lat(value):
    hemi = 'N' if value >= 0 else 'S'
    v = abs(value)
    deg = int(math.floor(v))
    rem = (v - deg) * 60.0
    minu = int(math.floor(rem))
    sec = int(round((rem - minu) * 60.0))
    if sec == 60:
        sec = 0
        minu += 1
    if minu == 60:
        minu = 0
        deg += 1
    return "{}{:02d}{:02d}{:02d}".format(hemi, deg, minu, sec)

def _decimal_a_dms_lon(value):
    hemi = 'E' if value >= 0 else 'W'
    v = abs(value)
    deg = int(math.floor(v))
    rem = (v - deg) * 60.0
    minu = int(math.floor(rem))
    sec = int(round((rem - minu) * 60.0))
    if sec == 60:
        sec = 0
        minu += 1
    if minu == 60:
        minu = 0
        deg += 1
    return "{}{:03d}{:02d}{:02d}".format(hemi, deg, minu, sec)

def LoadAirports(filename):
    aeroports = []
    if not os.path.isfile(filename):
        return aeroports
    f = open(filename, 'r', encoding='utf-8')
    lines = f.readlines()
    f.close()
    for line in lines:
        line = line.strip()
        if line == "":
            continue
        up = line.upper()
        if up.startswith("CODE ") or up.startswith("ICAO "):
            continue
        parts = line.split()
        if len(parts) < 3:
            continue
        code = parts[0].strip().upper()
        lat_str = parts[1].strip()
        lon_str = parts[2].strip()
        try:
            lat = _dms_str_a_decimal(lat_str)
            lon = _dms_str_a_decimal(lon_str)
            a = Airport(code, lat, lon)
            aeroports.append(a)
        except Exception:
            continue
    return aeroports

def SaveSchengenAirports(aeroports, filename):
    if not aeroports:
        return -1
    sch = []
    for a in aeroports:
        if getattr(a, "Schengen", False):
            sch.append(a)
    if len(sch) == 0:
        return -1
    f = open(filename, 'w', encoding='utf-8')
    f.write("CODE LAT LON\n")
    for a in sch:
        lat_dms = _decimal_a_dms_lat(a.lat)
        lon_dms = _decimal_a_dms_lon(a.lon)
        f.write("{} {} {}\n".format(a.code, lat_dms, lon_dms))
    f.close()
    return 0

def AddAirport(aeroports, aeroport):
    if aeroport is None:
        return -1
    code = getattr(aeroport, "code", "").upper()
    for a in aeroports:
        if getattr(a, "code", "").upper() == code:
            return 1
    aeroports.append(aeroport)
    return 0

def RemoveAirport(aeroports, code):
    if not code:
        return -1
    c = str(code).strip().upper()
    i = 0
    trobat = False
    while i < len(aeroports):
        if getattr(aeroports[i], "code", "").upper() == c:
            del aeroports[i]
            trobat = True
            break
        i += 1
    if trobat:
        return 0
    else:
        return -1

def PlotAirports(aeroports):
    schengen = 0
    for a in aeroports:
        if getattr(a, "Schengen", False):
            schengen += 1
    no_schengen = len(aeroports) - schengen

    labels = ["Aeroports"]
    sch_vals = [schengen]
    no_vals = [no_schengen]

    fig, ax = plt.subplots(figsize=(6,4))
    ax.bar(labels, sch_vals, label="Schengen", color="#2ca02c")
    ax.bar(labels, no_vals, bottom=sch_vals, label="No Schengen", color="#d62728")
    ax.set_ylabel("Nombre d'aeroports")
    ax.set_title("Comparació d'aeroports Schengen i no Schengen")
    ax.legend()
    plt.tight_layout()
    plt.show()

def _kml_color_for_schengen(is_schengen):
    if is_schengen:
        return "ff00ff00"
    else:
        return "ffff0000"

def MapAirports(aeroports, nom_fitxer="mapa_aeroports.kml"):
    kml_lines = []
    kml_lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    kml_lines.append('<kml xmlns="http://www.opengis.net/kml/2.2">')
    kml_lines.append('<Document>')
    kml_lines.append('<name>Mapa Aeroports</name>')

    kml_lines.append('<Style id="schengenStyle">')
    kml_lines.append('<IconStyle>')
    kml_lines.append('<color>{}</color>'.format(_kml_color_for_schengen(True)))
    kml_lines.append('<scale>1.2</scale>')
    kml_lines.append('<Icon><href>http://maps.google.com/mapfiles/kml/shapes/placemark_circle.png</href></Icon>')
    kml_lines.append('</IconStyle>')
    kml_lines.append('</Style>')

    kml_lines.append('<Style id="noschengenStyle">')
    kml_lines.append('<IconStyle>')
    kml_lines.append('<color>{}</color>'.format(_kml_color_for_schengen(False)))
    kml_lines.append('<scale>1.2</scale>')
    kml_lines.append('<Icon><href>http://maps.google.com/mapfiles/kml/shapes/placemark_circle.png</href></Icon>')
    kml_lines.append('</IconStyle>')
    kml_lines.append('</Style>')


    for a in aeroports:
        code = getattr(a, "code", None)
        lat = getattr(a, "lat", None)
        lon = getattr(a, "lon", None)
        sch = getattr(a, "Schengen", False)
        if code is None or lat is None or lon is None:
            continue
        kml_lines.append('<Placemark>')
        kml_lines.append('<name>{}</name>'.format(code))
        if sch:
            kml_lines.append('<styleUrl>#schengenStyle</styleUrl>')
        else:
            kml_lines.append('<styleUrl>#noschengenStyle</styleUrl>')
        kml_lines.append('<Point>')
        kml_lines.append('<coordinates>{:.6f},{:.6f},0</coordinates>'.format(lon, lat))
        kml_lines.append('</Point>')
        kml_lines.append('</Placemark>')


    kml_lines.append('</Document>')
    kml_lines.append('</kml>')


    f = open(nom_fitxer, 'w', encoding='utf-8')
    for line in kml_lines:
        f.write(line + "\n")
    f.close()
    print("Fitxer KML generat:", nom_fitxer)
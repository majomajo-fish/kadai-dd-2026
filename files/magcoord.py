"""双極子近似の地磁気座標（地磁気緯度・磁気地方時 MLT）
IGRF の双極子項 (g10, g11, h11) から双極子の軸を求め、座標を回転する。"""
import numpy as np
import pandas as pd

# IGRF-14 の双極子項 [nT]（5 年ごと。間は線形内挿）
IGRF = {1955: (-30554, -2250, 5815), 1960: (-30421, -2169, 5791), 1965: (-30334, -2119, 5776),
        1970: (-30220, -2068, 5737), 1975: (-30100, -2013, 5675), 1980: (-29992, -1956, 5604),
        1985: (-29873, -1905, 5500), 1990: (-29775, -1848, 5406), 1995: (-29692, -1784, 5306),
        2000: (-29619.4, -1728.2, 5186.1), 2005: (-29554.63, -1669.05, 5077.99),
        2010: (-29496.57, -1586.42, 4944.26), 2015: (-29441.46, -1501.77, 4795.99),
        2020: (-29403.41, -1451.37, 4653.35), 2025: (-29350.0, -1410.3, 4545.5)}


def dipole_axis(year):
    """北の地磁気極の方向（地心直交座標の単位ベクトル）"""
    ys = sorted(IGRF)
    g10, g11, h11 = [np.interp(year, ys, [IGRF[y][i] for y in ys]) for i in range(3)]
    m = -np.array([g11, h11, g10])
    return m / np.linalg.norm(m)


def rotation(year):
    """地理座標 → 地磁気座標の回転行列（行が地磁気座標の x, y, z 軸）"""
    z = dipole_axis(year)
    y = np.cross([0, 0, 1], z)
    y /= np.linalg.norm(y)
    x = np.cross(y, z)
    return np.vstack([x, y, z])


def unit(lat, lon):
    la, lo = np.deg2rad(lat), np.deg2rad(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)


def to_mag(lat, lon, year):
    """地理緯度・経度 → 地磁気緯度・経度 [deg]"""
    p = unit(np.asarray(lat, float), np.asarray(lon, float)) @ rotation(year).T
    return np.rad2deg(np.arcsin(p[..., 2])), np.rad2deg(np.arctan2(p[..., 1], p[..., 0]))


def from_mag(mlat, mlon, year):
    """地磁気緯度・経度 → 地理緯度・経度 [deg]"""
    p = unit(np.asarray(mlat, float), np.asarray(mlon, float)) @ rotation(year)
    return np.rad2deg(np.arcsin(p[..., 2])), np.rad2deg(np.arctan2(p[..., 1], p[..., 0]))


def subsolar(t):
    """太陽直下点の緯度・経度（簡易式。均時差は無視）"""
    doy = t.day_of_year
    dec = -23.44 * np.cos(2 * np.pi * (doy + 10) / 365)
    lon = (12 - (t.hour + t.minute / 60)) * 15
    return dec, lon


def mlt(mlon, t, year):
    """磁気地方時 [h]: 太陽直下点の地磁気経度で正午になるように測る"""
    _, mlon_sun = to_mag(*subsolar(t), year)
    return (12 + (np.asarray(mlon) - mlon_sun) / 15) % 24


def rotate_ne(lat, lon, north, east, year):
    """地理の北・東向き成分 → 地磁気の北・東向き成分"""
    p = unit(np.asarray(lat, float), np.asarray(lon, float))
    la, lo = np.deg2rad(lat), np.deg2rad(lon)
    en = np.stack([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)], axis=-1)
    ee = np.stack([-np.sin(lo), np.cos(lo), np.zeros_like(lo)], axis=-1)
    v = np.asarray(north)[..., None] * en + np.asarray(east)[..., None] * ee
    m = dipole_axis(year)
    mn = m - (p @ m)[..., None] * p                 # 地磁気の北向き（地磁気極へ向かう向き）
    mn /= np.linalg.norm(mn, axis=-1, keepdims=True)
    me = np.cross(mn, p)                            # 地磁気の東向き
    return (v * mn).sum(-1), (v * me).sum(-1)


if __name__ == "__main__":
    for y in [1957, 2024]:
        m = dipole_axis(y)
        print(y, "地磁気北極: 緯度 %.2f, 経度 %.2f" % (np.rad2deg(np.arcsin(m[2])), np.rad2deg(np.arctan2(m[1], m[0]))))
    print("柿岡の地磁気緯度 (2024):", to_mag(36.23, 140.19, 2024)[0])
    print("柿岡の地磁気緯度 (1957):", to_mag(36.23, 140.19, 1957)[0])
    t = pd.Timestamp("2024-05-11T02:29:30Z")
    print("柿岡の MLT:", mlt(to_mag(36.23, 140.19, 2024)[1], t, 2024), " LT:", (2.49 + 140.19 / 15) % 24)

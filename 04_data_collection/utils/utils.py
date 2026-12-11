"""從 Million Song Dataset 的 h5 檔取出本專案需要的欄位。"""

from . import hdf5_getters as g


def _to_str(value: bytes) -> str:
    return value.decode("utf-8")


def extract_h5_info(h5, i: int = 0) -> dict:
    """回傳第 i 首歌的歌手、歌曲與音訊特徵資料（Subset 每個檔案只有一首歌，i 通常是 0）。"""
    return {
        # 歌手
        "artist_id": _to_str(g.get_artist_id(h5, i)),
        "artist_name": _to_str(g.get_artist_name(h5, i)),
        "artist_hotness": float(g.get_artist_hotttnesss(h5, i)),
        "artist_terms": [_to_str(t) for t in g.get_artist_terms(h5, i)],
        "artist_terms_freq": g.get_artist_terms_freq(h5, i).tolist(),
        "artist_terms_weight": g.get_artist_terms_weight(h5, i).tolist(),
        # 歌曲
        "song_id": _to_str(g.get_song_id(h5, i)),
        "song_title": _to_str(g.get_title(h5, i)),
        "song_hotness": float(g.get_song_hotttnesss(h5, i)),
        "year": int(g.get_year(h5, i)),
        # 音訊特徵
        "audio_features": {
            "danceability": float(g.get_danceability(h5, i)),
            "energy": float(g.get_energy(h5, i)),
            "key": int(g.get_key(h5, i)),
            "loudness": float(g.get_loudness(h5, i)),
            "tempo": float(g.get_tempo(h5, i)),
        },
    }

"""9.1.3：把 BentoML 模型庫中的音樂熱門度模型包成 API 服務。

書上用 BentoML 0.13 的 BentoService、@artifacts、JsonInput，這些在 BentoML 1.0 已移除，
這裡改用 BentoML 1.4 的 @bentoml.service、@bentoml.api 寫法。
"""

from typing import Annotated

import bentoml
import pandas as pd
from pydantic import Field

FEATURES = ["year", "artist_hotness", "loudness", "tempo", "key", "listener_count", "total_plays"]


@bentoml.service(name="music_popularity_service")
class PredictionService:
    """將註冊的 sklearn 模型（含前處理的 Pipeline）打包為 API 服務。"""

    bento_model = bentoml.models.BentoModel("music_popularity_model:latest")

    def __init__(self) -> None:
        self.model = bentoml.sklearn.load_model(self.bento_model)

    @bentoml.api
    def predict(
        self,
        features: Annotated[list[float | None], Field(min_length=7, max_length=7)],
    ) -> dict:
        """依序輸入 year（不知道可填 null）、artist_hotness、loudness、tempo、key、listener_count、total_plays，
        回傳預測的歌曲熱門度（0～1）。"""
        data = pd.DataFrame([features], columns=FEATURES, dtype="float64")
        prediction = float(self.model.predict(data)[0])
        return {"prediction": round(prediction, 4)}

import numpy as np
import pandas as pd
import bentoml
import joblib

@bentoml.service(
    name="seattle_energy_predictor"
)
class SeattleEnergyService:
    def __init__(self):
        # Chargement direct du fichier joblib
        self.model = joblib.load("best_model.joblib")

    @bentoml.api
    def predict(self, data: dict) -> dict:
        df_input = pd.DataFrame([data])
        prediction = self.model.predict(df_input)
        return {
            "prediction_log_energy_use": float(prediction[0])
        }
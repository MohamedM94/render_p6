from pathlib import Path
import bentoml
from bentoml.exceptions import InvalidArgument
import joblib
import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

COLS_A_SUPPRIMER = ["YearBuilt", "PropertyGFAParking", "PropertyGFATotal"]
CHEMIN_MODELE = "meilleur_modele_energie.joblib"
ANNEE_REFERENCE = 2016


class BuildingInput(BaseModel):
    model_config = ConfigDict(strict=False, extra="ignore")

    NumberofBuildings: int = Field(..., ge=1, le=500)
    NumberofFloors: int = Field(..., ge=0, le=200)
    YearBuilt: int = Field(..., ge=1850, le=ANNEE_REFERENCE)
    PropertyGFATotal: float = Field(..., gt=0.0, le=10_000_000.0)
    PropertyGFAParking: float = Field(..., ge=0.0, le=5_000_000.0)
    Latitude: float = Field(..., ge=47.4, le=47.9)
    Longitude: float = Field(..., ge=-122.6, le=-122.1)
    BuildingType: str = Field(..., min_length=1)
    PrimaryPropertyType: str = Field(..., min_length=1)
    Neighborhood: str = Field(..., min_length=1)

    @model_validator(mode="after")
    def verifier_coherence_surfaces(self) -> "BuildingInput":
        if self.PropertyGFAParking > self.PropertyGFATotal:
            raise ValueError(
                "Champ 'PropertyGFAParking' : la surface de stationnement ne peut pas "
                "dépasser 'PropertyGFATotal'."
            )
        return self


def preparer_features_modele(
    df: pd.DataFrame,
    col_floors: str = "NumberofFloors",
    col_gfa_total: str = "PropertyGFATotal",
    col_parking: str = "PropertyGFAParking",
    col_year_built: str = "YearBuilt",
    exclure_parking: bool = True,
    annee_reference: int = ANNEE_REFERENCE,
    cols_a_supprimer: list[str] | None = None,
) -> pd.DataFrame:
    """Calcule automatiquement les variables métier puis supprime les colonnes sources choisies."""
    if cols_a_supprimer is None:
        cols_a_supprimer = COLS_A_SUPPRIMER

    df_out = df.copy()
    if df_out.empty:
        return df_out

    if col_gfa_total not in df_out.columns:
        raise ValueError(f"Colonne requise manquante : '{col_gfa_total}'.")
    if col_floors not in df_out.columns:
        raise ValueError(f"Colonne requise manquante : '{col_floors}'.")

    parking = (
        pd.to_numeric(df_out[col_parking], errors="coerce").fillna(0.0)
        if col_parking in df_out.columns
        else 0.0
    )
    gfa_total = pd.to_numeric(df_out[col_gfa_total], errors="coerce")
    floors = pd.to_numeric(df_out[col_floors], errors="coerce")

    surface_etages = gfa_total - parking if exclure_parking else gfa_total
    etages_valides = floors.where(floors > 0)
    df_out["New_surface_par_etage"] = surface_etages / etages_valides

    if col_year_built in df_out.columns:
        year_built = pd.to_numeric(df_out[col_year_built], errors="coerce")
        df_out["New_BuildingAge"] = annee_reference - year_built

    df_out["New_NonParkingGFA"] = gfa_total - parking
    gfa_valide = gfa_total.where(gfa_total > 0)
    df_out["New_ParkingRatio"] = parking / gfa_valide

    df_out = df_out.replace([np.inf, -np.inf], np.nan)

    if cols_a_supprimer:
        df_out = df_out.drop(columns=cols_a_supprimer, errors="ignore")

    return df_out


@bentoml.service(name="seattle_energy_predictor")
class SeattleEnergyService:
    def __init__(self) -> None:
        modele_path = Path(CHEMIN_MODELE)
        if not modele_path.exists():
            raise FileNotFoundError(
                f"Fichier modèle introuvable : '{CHEMIN_MODELE}'."
            )
        self.model = joblib.load(modele_path)

    @bentoml.api
    def predict(self, data: dict) -> dict:
        if not isinstance(data, dict) or not data:
            raise InvalidArgument("Requête rejetée : le champ 'data' doit être un dictionnaire non vide.")

        try:
            validated_input = BuildingInput.model_validate(data)
        except ValidationError as exc:
            details = [
                f"{'.'.join(str(loc) for loc in err['loc'])} ({err['msg']})"
                for err in exc.errors()
            ]
            raise InvalidArgument(
                f"Requête rejetée : données invalides -> {' | '.join(details)}"
            ) from exc

        df_input = pd.DataFrame([validated_input.model_dump()])
        df_prepare = preparer_features_modele(
            df=df_input,
            col_floors="NumberofFloors",
            col_gfa_total="PropertyGFATotal",
            col_parking="PropertyGFAParking",
            col_year_built="YearBuilt",
            exclure_parking=True,
            annee_reference=ANNEE_REFERENCE,
            cols_a_supprimer=COLS_A_SUPPRIMER,
        )
        prediction = self.model.predict(df_prepare)
        pred_log = float(prediction[0])
        pred_kbtu = float(np.expm1(pred_log))

        return {
            "prediction_log_energy_use": pred_log,
            "prediction_kbtu": pred_kbtu,
        }
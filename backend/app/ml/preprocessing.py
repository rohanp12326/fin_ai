import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from app.core.config import RANDOM_SEED


class PreprocessingEngine:
    """Handles all data preprocessing steps before model training."""

    def load_dataset(self, file_path: str) -> pd.DataFrame:
        """Load CSV from disk into a DataFrame."""
        return pd.read_csv(file_path)

    def clean_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fill numeric NaN with median, categorical with mode."""
        df = df.copy()
        df.drop_duplicates(inplace=True)
        for col in df.columns:
            if df[col].isnull().sum() == 0:
                continue
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col].fillna(df[col].median(), inplace=True)
            else:
                mode_val = df[col].mode()
                if len(mode_val) > 0:
                    df[col].fillna(mode_val[0], inplace=True)
        return df

    def encode_categorical_columns(
        self, df: pd.DataFrame, exclude_cols: list[str] | None = None
    ) -> tuple[pd.DataFrame, dict[str, LabelEncoder]]:
        """
        Label-encode all categorical columns.
        Returns encoded DataFrame and a dict of encoders per column.
        """
        df = df.copy()
        encoders: dict[str, LabelEncoder] = {}
        exclude = set(exclude_cols or [])
        for col in df.select_dtypes(include=["object", "category"]).columns:
            if col in exclude:
                continue
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            encoders[col] = le
        return df, encoders

    def split_features_target(
        self, df: pd.DataFrame, target_column: str
    ) -> tuple[pd.DataFrame, pd.Series]:
        """Separate features X and target y."""
        if target_column not in df.columns:
            from app.core.exceptions import TargetColumnNotFound
            raise TargetColumnNotFound(target_column)
        X = df.drop(columns=[target_column])
        y = df[target_column]
        return X, y

    def train_test_split_data(
        self, X: pd.DataFrame, y: pd.Series, test_size: float = 0.2
    ) -> tuple:
        """Split into train/test with fixed random seed."""
        return train_test_split(
            X, y,
            test_size=test_size,
            random_state=RANDOM_SEED,
            stratify=y if y.nunique() == 2 else None,
        )

    def preprocess(
        self,
        file_path: str,
        target_column: str,
        sensitive_columns: list[str],
        test_size: float = 0.2,
    ) -> dict:
        """
        Full preprocessing pipeline.
        Returns dict with X_train, X_test, y_train, y_test,
        feature_names, encoders, and original_df.
        """
        df_raw = self.load_dataset(file_path)
        df_clean = self.clean_missing_values(df_raw)

        # Keep original for fairness evaluation (before encoding)
        df_original = df_clean.copy()

        # Encode but preserve target as-is for classification
        df_encoded, encoders = self.encode_categorical_columns(
            df_clean, exclude_cols=[target_column]
        )

        # Encode target if categorical
        if not pd.api.types.is_numeric_dtype(df_encoded[target_column]):
            le_target = LabelEncoder()
            df_encoded[target_column] = le_target.fit_transform(
                df_encoded[target_column].astype(str)
            )
            encoders[target_column] = le_target

        X, y = self.split_features_target(df_encoded, target_column)
        X_train, X_test, y_train, y_test = self.train_test_split_data(X, y, test_size)

        return {
            "X_train": X_train,
            "X_test": X_test,
            "y_train": y_train,
            "y_test": y_test,
            "feature_names": list(X.columns),
            "encoders": encoders,
            "df_original": df_original,
            "df_encoded": df_encoded,
        }

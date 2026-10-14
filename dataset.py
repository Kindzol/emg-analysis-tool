from dataclasses import dataclass
import pandas as pd
from processing import process_file
from pattern_parser import pattern_parser


@dataclass
class Dataset:
    path: str
    info: dict
    emg: pd.DataFrame
    contractions: list
    features_df: pd.DataFrame
    removed: int


def load_dataset(path):
    emg, contractions, features_df, removed = process_file(path)
    info = pattern_parser(path)
    return Dataset(path, info, emg, contractions, features_df, removed)
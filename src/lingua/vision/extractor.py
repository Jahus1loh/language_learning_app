"""Builds the behavioral monitor's FeatureExtractor with thresholds from conf.toml."""
from src.behavioral_monitor.feature_extractor import FeatureExtractor
from src.lingua.config.settings import section


def extractor_settings():
    return dict(section("vision")["extractor"])


def build_extractor():
    return FeatureExtractor(**extractor_settings())

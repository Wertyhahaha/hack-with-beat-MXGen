import toml
import os

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'streamlit', 'config.toml')

class Config:
    _config = None

    @classmethod
    def load(cls):
        if cls._config is None:
            cls._config = toml.load(CONFIG_PATH)
        return cls._config

    @classmethod
    def get(cls, *keys, default=None):
        cfg = cls.load()
        for key in keys:
            if key in cfg:
                cfg = cfg[key]
            else:
                return default
        return cfg

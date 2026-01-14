"""
Configurações da aplicação
"""
from pydantic_settings import BaseSettings
from typing import List, Union
import json
import os


class Settings(BaseSettings):
    """Configurações da aplicação"""
    
    # App
    app_name: str = "Villa Paraíso Backend"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Database
    database_url: str
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # CORS - aceita string JSON ou lista
    cors_origins: Union[str, List[str]] = ["http://localhost:3000", "http://localhost:5173"]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Se cors_origins for string JSON, converter para lista
        if isinstance(self.cors_origins, str):
            try:
                self.cors_origins = json.loads(self.cors_origins)
            except json.JSONDecodeError:
                # Se não for JSON válido, usar como lista com um item
                self.cors_origins = [self.cors_origins]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

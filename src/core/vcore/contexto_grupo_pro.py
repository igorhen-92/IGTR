from dataclasses import dataclass
from typing import Dict, List
from enum import Enum

class GroupMomentum(Enum):
    LEADING = "LEADING" # Setor estourando (Liderando o Mercado)
    LAGGING = "LAGGING" # Setor esquecido
    ROTATING_IN = "ROTATING_IN" # Smart Money injetando capital no setor
    ROTATING_OUT = "ROTATING_OUT" # Fuga de liquidez inter-setorial

@dataclass
class GroupContextPack:
    sector_momentum: GroupMomentum
    asset_rs_vs_group: float # Relative Strength do ativo contra as pares (0 a 100)
    group_cohesion: float # Se a força é orgânica (todos sobem) ou se é erro de 1 ativo distorcendo (0 a 1)

class ContextoGrupoPro:
    """
    Biblioteca 5: Força Setorial / Grupo.
    Exclusiva para avaliar fluxo Inter-mercado (Ex: Gráfico Setorial de Bancos (IFNC) pra validar BBAS3).
    Impede de apostar num setup bom num ativo de um setor apodrecendo.
    """
    def __init__(self, sector_id: str):
        self.sector_id = sector_id

    def evaluate_sector_flow(self) -> GroupContextPack:
        """
        Retorna o score de Liderança do Ativo contra a Própria Matilha.
        """
        # Ex: Detectado que a Cesta IFNC está com forte alocação (Rotation IN)
        # e o ativo sob judice performa no top quartile.
        return GroupContextPack(
            sector_momentum=GroupMomentum.ROTATING_IN,
            asset_rs_vs_group=88.5, # Ativo muito superior aos vizinhos de setor
            group_cohesion=0.75 # Subida orgânica do grupo
        )

import json
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional

@dataclass
class LegacyPayloadModel:
    msg_telegram: str
    evento: str
    acao: str
    tipo: str
    metodo: str
    continuacao: bool
    ativo: str
    exchange: str
    tf: str
    preco: float
    tp1: float
    tp2: float
    qtdtp1: int
    qtdtp2: int
    stop: float
    quantidade: int
    codigo: str
    tradeId: str
    tradeIdPrev: str
    legId: str
    legSeq: int
    legIdPrev: str
    parcialLeg: str
    hora_envio_br: str
    rr: float
    status: str = "OK"
    versao: str = "1.39.4"
    trendState: str = ""
    atrRegime: str = ""
    janela: str = ""
    posSideBefore: str = "FLAT"
    metodo_tag: str = ""
    score: float = 0.0
    marketRegime: str = ""
    contextMult: str = ""
    dayKey: int = 0
    opSeq: int = 0
    opId: str = ""
    motivoExec: str = ""

@dataclass
class DeliveryEvidencePack:
    schema_version: str
    tracking_id: str
    data_integrity_flag: bool
    source_consistency_flag: bool
    payload_rendered: str # JSON Str do Array esperado pelo Make.com

class RegistrosPro:
    """
    Biblioteca 13: Cimentação do Snapshot ("O Escrivão").
    Incorretamente formatada na primeira versão. Refatorada para suportar ESTRITAMENTE 
    o array de formato legado Institucional (Alerta Trader Make.com) 
    impedindo falhas de key-error nas requisições JSON POST.
    """
    def __init__(self, api_schema: str = "1.39.4"):
        self.schema = api_schema

    def seal_transaction_v2(self, payload_obj: LegacyPayloadModel) -> DeliveryEvidencePack:
        """
        Recebe a DataClass estruturada e converte de forma segura em Array JSON.
        Esta arquitetura obriga as camadas superiores a passarem TODOS OS CAMPOS exatos do Schema V1 original do TradingView.
        """
        # Proteção contra erros de arredondamento em envio de float
        try:
            dict_rep = asdict(payload_obj)
            # Regras robustas de arredondamento pré-json genérico
            for key in ['preco', 'tp1', 'tp2', 'stop', 'rr', 'score']:
                 if isinstance(dict_rep[key], float):
                      dict_rep[key] = round(dict_rep[key], 5)
                      
            # Make.com historicamente consome o JSON encapsulado num array
            json_payload = json.dumps([dict_rep], ensure_ascii=False, separators=(',', ':'))
            
            return DeliveryEvidencePack(
                schema_version=self.schema,
                tracking_id=payload_obj.opId,
                data_integrity_flag=True,
                source_consistency_flag=True,
                payload_rendered=json_payload
            )
        except Exception as e:
            # Degradação Gracil
            return DeliveryEvidencePack(
                schema_version=self.schema,
                tracking_id="CORRUPTED_SEAL",
                data_integrity_flag=False,
                source_consistency_flag=False,
                payload_rendered=f'[{{"status": "ERROR", "error_reason": "{str(e)}"}}]',
            )

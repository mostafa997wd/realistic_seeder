from dataclasses import dataclass

@dataclass
class ForeignKey:
    column: str
    ref_table: str
    ref_column: str
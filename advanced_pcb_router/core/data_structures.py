"""
Estruturas de dados para o Advanced PCB Router
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Any
from enum import Enum

class LayerType(Enum):
    TOP_COPPER = "Top"
    BOTTOM_COPPER = "Bottom"
    INNER_1 = "Inner1"
    INNER_2 = "Inner2"
    TOP_SOLDER = "SolderTop"
    BOTTOM_SOLDER = "SolderBottom"
    TOP_SILK = "SilkTop"
    BOTTOM_SILK = "SilkBottom"
    DRILL = "Drill"

class ViaType(Enum):
    THROUGH_HOLE = "Through"
    BLIND = "Blind"
    BURIED = "Buried"
    MICRO = "Micro"

class RoutingAlgorithm(Enum):
    ASTAR_ADVANCED = "A* Avançado"
    DIJKSTRA_OPTIMIZED = "Dijkstra Otimizado"
    GENETIC_MULTI = "Algoritmo Genético Multi-Objetivo"
    NEURAL_NETWORK = "Rede Neural"
    SIMULATED_ANNEALING = "Simulated Annealing"
    ANT_COLONY = "Colônia de Formigas"
    PARTICLE_SWARM = "Enxame de Partículas"
    HYBRID_AI = "IA Híbrida"

@dataclass
class DesignRule:
    name: str
    min_trace_width: float = 0.1  # mm
    max_trace_width: float = 10.0  # mm
    min_via_size: float = 0.2  # mm
    min_via_drill: float = 0.1  # mm
    min_clearance: float = 0.1  # mm
    max_length: float = 1000.0  # mm
    impedance: Optional[float] = None
    differential_impedance: Optional[float] = None
    max_via_count: int = 100
    preferred_layers: List[LayerType] = field(default_factory=list)
    avoid_layers: List[LayerType] = field(default_factory=list)
    priority: int = 1
    is_power: bool = False
    is_ground: bool = False
    is_clock: bool = False
    is_differential: bool = False

@dataclass
class Pin:
    number: str
    x: float
    y: float
    layer: LayerType
    diameter: float = 0.6
    net: Optional[str] = None

@dataclass
class Component:
    name: str
    x: float
    y: float
    rotation: float = 0.0
    layer: LayerType = LayerType.TOP_COPPER
    pins: List[Pin] = field(default_factory=list)
    width: float = 5.0
    height: float = 3.0
    package: str = "Generic"

@dataclass
class Via:
    x: float
    y: float
    size: float
    drill: float
    via_type: ViaType = ViaType.THROUGH_HOLE
    start_layer: LayerType = LayerType.TOP_COPPER
    end_layer: LayerType = LayerType.BOTTOM_COPPER
    net: Optional[str] = None

@dataclass
class TraceSegment:
    start_x: float
    start_y: float
    end_x: float
    end_y: float
    width: float
    layer: LayerType
    net: str

@dataclass
class Net:
    name: str
    pins: List[str] = field(default_factory=list)
    priority: int = 1
    rule: Optional[DesignRule] = None
    routed: bool = False
    traces: List[TraceSegment] = field(default_factory=list)
    vias: List[Via] = field(default_factory=list)
    length: float = 0.0
    delay: float = 0.0
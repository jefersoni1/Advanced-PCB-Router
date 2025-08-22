"""
Diálogos da interface gráfica
"""

from multiprocessing import cpu_count

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout, 
                             QCheckBox, QSpinBox, QDialogButtonBox, QGroupBox, 
                             QLineEdit, QDoubleSpinBox, QHBoxLayout)
from PyQt5.QtCore import Qt

from core.data_structures import DesignRule

class PreferencesDialog(QDialog):
    """Diálogo de preferências avançadas"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Preferências Avançadas")
        self.setFixedSize(500, 400)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Tabs
        tabs = QTabWidget()
        
        # General tab
        general_tab = QWidget()
        general_layout = QFormLayout(general_tab)
        
        self.auto_save_check = QCheckBox()
        self.backup_check = QCheckBox()
        self.threads_spin = QSpinBox()
        self.threads_spin.setRange(1, cpu_count())
        self.threads_spin.setRange(1, cpu_count())
        self.threads_spin.setValue(cpu_count())
        
        general_layout.addRow("Auto salvar:", self.auto_save_check)
        general_layout.addRow("Backup automático:", self.backup_check)
        general_layout.addRow("Threads:", self.threads_spin)
        
        tabs.addTab(general_tab, "Geral")
        
        # Routing tab
        routing_tab = QWidget()
        routing_layout = QFormLayout(routing_tab)
        
        self.via_optimization_check = QCheckBox()
        self.via_optimization_check.setChecked(True)
        self.trace_optimization_check = QCheckBox()
        self.trace_optimization_check.setChecked(True)
        self.crosstalk_analysis_check = QCheckBox()
        
        routing_layout.addRow("Otimização de vias:", self.via_optimization_check)
        routing_layout.addRow("Otimização de trilhas:", self.trace_optimization_check)
        routing_layout.addRow("Análise de crosstalk:", self.crosstalk_analysis_check)
        
        tabs.addTab(routing_tab, "Roteamento")
        
        # Display tab
        display_tab = QWidget()
        display_layout = QFormLayout(display_tab)
        
        self.antialiasing_check = QCheckBox()
        self.antialiasing_check.setChecked(True)
        self.grid_check = QCheckBox()
        self.grid_check.setChecked(True)
        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(30, 120)
        self.fps_spin.setValue(60)
        
        display_layout.addRow("Anti-aliasing:", self.antialiasing_check)
        display_layout.addRow("Mostrar grid:", self.grid_check)
        display_layout.addRow("FPS máximo:", self.fps_spin)
        
        tabs.addTab(display_tab, "Visualização")
        
        layout.addWidget(tabs)
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class DesignRuleDialog(QDialog):
    """Diálogo para editar regras de design"""
    
    def __init__(self, rule=None, parent=None):
        super().__init__(parent)
        self.rule = rule or DesignRule("Nova Regra")
        self.setWindowTitle("Regra de Design")
        self.setFixedSize(400, 600)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Basic info
        basic_group = QGroupBox("Informações Básicas")
        basic_layout = QFormLayout(basic_group)
        
        self.name_edit = QLineEdit(self.rule.name)
        self.priority_spin = QSpinBox()
        self.priority_spin.setRange(1, 10)
        self.priority_spin.setValue(self.rule.priority)
        
        basic_layout.addRow("Nome:", self.name_edit)
        basic_layout.addRow("Prioridade:", self.priority_spin)
        
        layout.addWidget(basic_group)
        
        # Electrical
        electrical_group = QGroupBox("Parâmetros Elétricos")
        electrical_layout = QFormLayout(electrical_group)
        
        self.min_trace_spin = QDoubleSpinBox()
        self.min_trace_spin.setRange(0.05, 10.0)
        self.min_trace_spin.setValue(self.rule.min_trace_width)
        self.min_trace_spin.setSuffix(" mm")
        self.min_trace_spin.setDecimals(3)
        
        self.max_trace_spin = QDoubleSpinBox()
        self.max_trace_spin.setRange(0.1, 20.0)
        self.max_trace_spin.setValue(self.rule.max_trace_width)
        self.max_trace_spin.setSuffix(" mm")
        self.max_trace_spin.setDecimals(3)
        
        self.clearance_spin = QDoubleSpinBox()
        self.clearance_spin.setRange(0.05, 5.0)
        self.clearance_spin.setValue(self.rule.min_clearance)
        self.clearance_spin.setSuffix(" mm")
        self.clearance_spin.setDecimals(3)
        
        self.impedance_spin = QDoubleSpinBox()
        self.impedance_spin.setRange(10.0, 200.0)
        self.impedance_spin.setValue(self.rule.impedance or 50.0)
        self.impedance_spin.setSuffix(" Ω")
        self.impedance_spin.setDecimals(1)
        
        electrical_layout.addRow("Largura mín. trilha:", self.min_trace_spin)
        electrical_layout.addRow("Largura máx. trilha:", self.max_trace_spin)
        electrical_layout.addRow("Clearance mínimo:", self.clearance_spin)
        electrical_layout.addRow("Impedância:", self.impedance_spin)
        
        layout.addWidget(electrical_group)
        
        # Via parameters
        via_group = QGroupBox("Parâmetros de Vias")
        via_layout = QFormLayout(via_group)
        
        self.via_size_spin = QDoubleSpinBox()
        self.via_size_spin.setRange(0.1, 2.0)
        self.via_size_spin.setValue(self.rule.min_via_size)
        self.via_size_spin.setSuffix(" mm")
        self.via_size_spin.setDecimals(3)
        
        self.via_drill_spin = QDoubleSpinBox()
        self.via_drill_spin.setRange(0.05, 1.0)
        self.via_drill_spin.setValue(self.rule.min_via_drill)
        self.via_drill_spin.setSuffix(" mm")
        self.via_drill_spin.setDecimals(3)
        
        via_layout.addRow("Tamanho mín. via:", self.via_size_spin)
        via_layout.addRow("Furo mín. via:", self.via_drill_spin)
        
        layout.addWidget(via_group)
        
        # Signal type
        signal_group = QGroupBox("Tipo de Sinal")
        signal_layout = QVBoxLayout(signal_group)
        
        self.power_check = QCheckBox("Alimentação")
        self.power_check.setChecked(self.rule.is_power)
        self.ground_check = QCheckBox("Terra")
        self.ground_check.setChecked(self.rule.is_ground)
        self.clock_check = QCheckBox("Clock")
        self.clock_check.setChecked(self.rule.is_clock)
        self.differential_check = QCheckBox("Diferencial")
        self.differential_check.setChecked(self.rule.is_differential)
        
        signal_layout.addWidget(self.power_check)
        signal_layout.addWidget(self.ground_check)
        signal_layout.addWidget(self.clock_check)
        signal_layout.addWidget(self.differential_check)
        
        layout.addWidget(signal_group)
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_rule(self):
        """Retorna regra editada"""
        self.rule.name = self.name_edit.text()
        self.rule.priority = self.priority_spin.value()
        self.rule.min_trace_width = self.min_trace_spin.value()
        self.rule.max_trace_width = self.max_trace_spin.value()
        self.rule.min_clearance = self.clearance_spin.value()
        self.rule.impedance = self.impedance_spin.value()
        self.rule.min_via_size = self.via_size_spin.value()
        self.rule.min_via_drill = self.via_drill_spin.value()
        self.rule.is_power = self.power_check.isChecked()
        self.rule.is_ground = self.ground_check.isChecked()
        self.rule.is_clock = self.clock_check.isChecked()
        self.rule.is_differential = self.differential_check.isChecked()
        
        return self.rule
"""
Janela principal da interface gráfica
"""

import sys
import time
import multiprocessing
from pathlib import Path

# OpenGL import with silent fallback
try:
    from PyQt5.QtOpenGL import QOpenGLWidget
    import OpenGL.GL as gl
    HAS_OPENGL = True
except ImportError:
    HAS_OPENGL = False
    QOpenGLWidget = None

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QFormLayout,
    QComboBox, QCheckBox, QSpinBox, QDoubleSpinBox, QPushButton, QTreeWidget,
    QTreeWidgetItem, QTextEdit, QStatusBar, QToolBar, QAction, QMessageBox,
    QFileDialog, QProgressBar, QLabel, QGridLayout, QDialogButtonBox, QTabWidget,
    QDialog, QLineEdit
)
from PyQt5.QtCore import Qt, QTime
from PyQt5.QtGui import QIcon, QBrush, QColor

from core.data_structures import *
from core.router_engine import AdvancedPCBRouter
from gui.threads import RoutingThread
from gui.canvas import PCBCanvas2D
from gui.dialogs import PreferencesDialog, DesignRuleDialog

class AdvancedPCBRouterGUI(QMainWindow):
    """Interface principal do Advanced PCB Router"""
    
    def __init__(self):
        super().__init__()
        self.router = AdvancedPCBRouter()
        self.routing_thread = None
        self.init_ui()
    
    def init_ui(self):
        """Inicializa interface do usuário"""
        self.setWindowTitle("Advanced PCB Router v2.0 Professional")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Left panel (controls)
        left_panel = QWidget()
        left_panel.setFixedWidth(300)
        left_layout = QVBoxLayout(left_panel)
        
        # Right panel (canvas and log)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create toolbar
        self.create_toolbar()
        
        # Create controls
        self.create_control_panel(left_layout)
        
        # Create canvas
        self.canvas = PCBCanvas2D()
        right_layout.addWidget(self.canvas, 3)
        
        # Create log
        self.create_log_panel(right_layout)
        
        # Add panels to main layout
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Pronto")
        
        # Update initial state
        self.route_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        self.stop_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
    
    def create_menu_bar(self):
        """Cria barra de menu"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("Arquivo")
        
        new_action = QAction("Novo Projeto", self)
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        load_action = QAction("Carregar DSN", self)
        load_action.triggered.connect(self.load_dsn_file)
        file_menu.addAction(load_action)
        
        export_menu = file_menu.addMenu("Exportar")
        
        export_dsn_action = QAction("DSN", self)
        export_dsn_action.triggered.connect(lambda: self.export_specific_format('dsn'))
        export_menu.addAction(export_dsn_action)
        
        export_json_action = QAction("JSON", self)
        export_json_action.triggered.connect(lambda: self.export_specific_format('json'))
        export_menu.addAction(export_json_action)
        
        export_kicad_action = QAction("KiCad", self)
        export_kicad_action.triggered.connect(lambda: self.export_specific_format('kicad'))
        export_menu.addAction(export_kicad_action)
        
        export_gerber_action = QAction("Gerber", self)
        export_gerber_action.triggered.connect(lambda: self.export_specific_format('gerber'))
        export_menu.addAction(export_gerber_action)
        
        exit_action = QAction("Sair", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu("Editar")
        
        prefs_action = QAction("Preferências", self)
        prefs_action.triggered.connect(self.show_preferences)
        edit_menu.addAction(prefs_action)
        
        # View menu
        view_menu = menubar.addMenu("Visualizar")
        
        zoom_in_action = QAction("Zoom In", self)
        zoom_in_action.triggered.connect(self.zoom_in)
        view_menu.addAction(zoom_in_action)
        
        zoom_out_action = QAction("Zoom Out", self)
        zoom_out_action.triggered.connect(self.zoom_out)
        view_menu.addAction(zoom_out_action)
        
        fit_action = QAction("Ajustar Visualização", self)
        fit_action.triggered.connect(self.fit_view)
        view_menu.addAction(fit_action)
        
        # Tools menu
        tools_menu = menubar.addMenu("Ferramentas")
        
        drc_action = QAction("Design Rule Check", self)
        drc_action.triggered.connect(self.run_drc)
        tools_menu.addAction(drc_action)
        
        optimize_action = QAction("Otimizar Roteamento", self)
        optimize_action.triggered.connect(self.optimize_routing)
        tools_menu.addAction(optimize_action)
        
        cleanup_action = QAction("Limpar Vias", self)
        cleanup_action.triggered.connect(self.cleanup_vias)
        tools_menu.addAction(cleanup_action)
        
        # Help menu
        help_menu = menubar.addMenu("Ajuda")
        
        about_action = QAction("Sobre", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_toolbar(self):
        """Cria barra de ferramentas"""
        toolbar = QToolBar("Ferramentas Principais")
        self.addToolBar(toolbar)
        
        # Tool buttons
        self.load_btn = QAction(QIcon(), "Carregar DSN", self)
        self.load_btn.triggered.connect(self.load_dsn_file)
        toolbar.addAction(self.load_btn)
        
        self.route_btn = QAction(QIcon(), "Iniciar Roteamento", self)
        self.route_btn.triggered.connect(self.start_routing)
        toolbar.addAction(self.route_btn)
        
        self.stop_btn = QAction(QIcon(), "Parar Roteamento", self)
        self.stop_btn.triggered.connect(self.stop_routing)
        toolbar.addAction(self.stop_btn)
        
        self.export_btn = QAction(QIcon(), "Exportar", self)
        self.export_btn.triggered.connect(self.export_results)
        toolbar.addAction(self.export_btn)
        
        toolbar.addSeparator()
        
        self.zoom_in_btn = QAction(QIcon(), "Zoom In", self)
        self.zoom_in_btn.triggered.connect(self.zoom_in)
        toolbar.addAction(self.zoom_in_btn)
        
        self.zoom_out_btn = QAction(QIcon(), "Zoom Out", self)
        self.zoom_out_btn.triggered.connect(self.zoom_out)
        toolbar.addAction(self.zoom_out_btn)
        
        self.fit_btn = QAction(QIcon(), "Ajustar", self)
        self.fit_btn.triggered.connect(self.fit_view)
        toolbar.addAction(self.fit_btn)
    
    def create_control_panel(self, layout):
        """Cria painel de controle"""
        # Algorithm selection
        algo_group = QGroupBox("Algoritmo de Roteamento")
        algo_layout = QVBoxLayout(algo_group)
        
        self.algo_combo = QComboBox()
        for algo in RoutingAlgorithm:
            self.algo_combo.addItem(algo.value, algo)
        algo_layout.addWidget(self.algo_combo)
        
        layout.addWidget(algo_group)
        
        # Settings group
        settings_group = QGroupBox("Configurações")
        settings_layout = QFormLayout(settings_group)
        
        self.enable_3d_check = QCheckBox()
        self.enable_3d_check.setChecked(True)
        settings_layout.addRow("Roteamento 3D:", self.enable_3d_check)
        
        self.enable_ai_check = QCheckBox()
        self.enable_ai_check.setChecked(True)
        settings_layout.addRow("Otimização por IA:", self.enable_ai_check)
        
        self.cpu_cores_spin = QSpinBox()
        self.cpu_cores_spin.setRange(1, multiprocessing.cpu_count())
        self.cpu_cores_spin.setValue(multiprocessing.cpu_count())
        settings_layout.addRow("Núcleos CPU:", self.cpu_cores_spin)
        
        self.grid_resolution_spin = QDoubleSpinBox()
        self.grid_resolution_spin.setRange(0.01, 1.0)
        self.grid_resolution_spin.setValue(0.025)
        self.grid_resolution_spin.setSuffix(" mm")
        settings_layout.addRow("Resolução de Grid:", self.grid_resolution_spin)
        
        self.max_iterations_spin = QSpinBox()
        self.max_iterations_spin.setRange(100, 100000)
        self.max_iterations_spin.setValue(10000)
        settings_layout.addRow("Máx. Iterações:", self.max_iterations_spin)
        
        layout.addWidget(settings_group)
        
        # Statistics group
        stats_group = QGroupBox("Estatísticas")
        stats_layout = QGridLayout(stats_group)
        
        stats_layout.addWidget(QLabel("Componentes:"), 0, 0)
        self.components_label = QLabel("0")
        stats_layout.addWidget(self.components_label, 0, 1)
        
        stats_layout.addWidget(QLabel("Redes:"), 1, 0)
        self.nets_label = QLabel("0")
        stats_layout.addWidget(self.nets_label, 1, 1)
        
        stats_layout.addWidget(QLabel("Roteadas:"), 2, 0)
        self.routed_label = QLabel("0")
        stats_layout.addWidget(self.routed_label, 2, 1)
        
        stats_layout.addWidget(QLabel("Conclusão:"), 3, 0)
        self.completion_label = QLabel("0%")
        stats_layout.addWidget(self.completion_label, 3, 1)
        
        stats_layout.addWidget(QLabel("Trilhas:"), 4, 0)
        self.traces_label = QLabel("0")
        stats_layout.addWidget(self.traces_label, 4, 1)
        
        stats_layout.addWidget(QLabel("Vias:"), 5, 0)
        self.vias_label = QLabel("0")
        stats_layout.addWidget(self.vias_label, 5, 1)
        
        stats_layout.addWidget(QLabel("Comprimento:"), 6, 0)
        self.length_label = QLabel("0.00 mm")
        stats_layout.addWidget(self.length_label, 6, 1)
        
        layout.addWidget(stats_group)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.clear_btn = QPushButton("Limpar Roteamento")
        self.clear_btn.clicked.connect(self.clear_routing)
        button_layout.addWidget(self.clear_btn)
        
        self.rules_btn = QPushButton("Regras de Design")
        self.rules_btn.clicked.connect(self.show_preferences)
        button_layout.addWidget(self.rules_btn)
        
        layout.addLayout(button_layout)
        
        # Layer visibility
        layer_group = QGroupBox("Visibilidade de Camadas")
        layer_layout = QVBoxLayout(layer_group)
        
        self.layer_checks = {}
        for layer in LayerType:
            check = QCheckBox(layer.value)
            check.setChecked(True)
            check.stateChanged.connect(self.update_canvas)
            self.layer_checks[layer] = check
            layer_layout.addWidget(check)
        
        layout.addWidget(layer_group)
        
        # Nets list
        nets_group = QGroupBox("Lista de Redes")
        nets_layout = QVBoxLayout(nets_group)
        
        self.nets_list = QTreeWidget()
        self.nets_list.setHeaderLabels(["Rede", "Status", "Prioridade"])
        self.nets_list.setColumnWidth(0, 100)
        self.nets_list.setColumnWidth(1, 100)
        self.nets_list.setColumnWidth(2, 80)
        nets_layout.addWidget(self.nets_list)
        
        layout.addWidget(nets_group)
        
        # Design rules tree
        rules_group = QGroupBox("Regras de Design")
        rules_layout = QVBoxLayout(rules_group)
        
        self.rules_tree = QTreeWidget()
        self.rules_tree.setHeaderLabels(["Regra", "Prioridade"])
        rules_layout.addWidget(self.rules_tree)
        
        rules_btn_layout = QHBoxLayout()
        self.add_rule_btn = QPushButton("Adicionar")
        self.add_rule_btn.clicked.connect(self.add_design_rule)
        rules_btn_layout.addWidget(self.add_rule_btn)
        
        self.edit_rule_btn = QPushButton("Editar")
        self.edit_rule_btn.clicked.connect(self.edit_design_rule)
        rules_btn_layout.addWidget(self.edit_rule_btn)
        
        self.del_rule_btn = QPushButton("Remover")
        self.del_rule_btn.clicked.connect(self.delete_design_rule)
        rules_btn_layout.addWidget(self.del_rule_btn)
        
        rules_layout.addLayout(rules_btn_layout)
        layout.addWidget(rules_group)
        
        # Populate rules tree
        self.populate_rules_tree()
    
    def create_log_panel(self, layout):
        """Cria painel de log"""
        log_group = QGroupBox("Log do Sistema")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        log_layout.addWidget(self.log_text)
        
        log_btn_layout = QHBoxLayout()
        self.clear_log_btn = QPushButton("Limpar Log")
        self.clear_log_btn.clicked.connect(lambda: self.log_text.clear())
        log_btn_layout.addWidget(self.clear_log_btn)
        
        self.save_log_btn = QPushButton("Salvar Log")
        self.save_log_btn.clicked.connect(self.save_log)
        log_btn_layout.addWidget(self.save_log_btn)
        
        log_layout.addLayout(log_btn_layout)
        layout.addWidget(log_group)
    
    def populate_rules_tree(self):
        """Preenche árvore de regras"""
        self.rules_tree.clear()
        
        for name, rule in self.router.design_rules.items():
            item = QTreeWidgetItem()
            item.setText(0, name)
            item.setText(1, str(rule.priority))
            
            # Add sub-items for rule details
            details = QTreeWidgetItem(item)
            details.setText(0, f"Largura mín. trilha: {rule.min_trace_width}mm")
            
            details = QTreeWidgetItem(item)
            details.setText(0, f"Clearance: {rule.min_clearance}mm")
            
            if rule.is_power:
                details = QTreeWidgetItem(item)
                details.setText(0, "Tipo: Alimentação")
            
            self.rules_tree.addTopLevelItem(item)
        
        self.rules_tree.expandAll()
    
    def new_project(self):
        """Novo projeto"""
        reply = QMessageBox.question(
            self, 
            "Novo Projeto", 
            "Criar novo projeto? Todos os dados atuais serão perdidos.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.router = AdvancedPCBRouter()
            self.update_statistics()
            self.update_nets_list()
            self.update_canvas()
            self.route_btn.setEnabled(False)
            self.export_btn.setEnabled(False)
            self.log("Novo projeto criado")
    
    def load_dsn_file(self):
        """Carrega arquivo DSN"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Carregar arquivo DSN",
            "",
            "DSN Files (*.dsn);;Text Files (*.txt);;All Files (*)"
        )
        
        if file_path:
            self.log(f"Carregando: {file_path}")
            
            if self.router.load_dsn_file(file_path):
                self.log("Arquivo carregado com sucesso!")
                self.log(f"Componentes: {len(self.router.components)}")
                self.log(f"Redes: {len(self.router.nets)}")
                
                self.route_btn.setEnabled(True)
                self.update_statistics()
                self.update_nets_list()
                self.update_canvas()  # Esta linha é crucial
                
                self.status_bar.showMessage(f"Arquivo carregado: {Path(file_path).name}")
            else:
                self.log("Erro ao carregar arquivo!")
                QMessageBox.warning(self, "Erro", "Não foi possível carregar o arquivo DSN.")
    
    def start_routing(self):
        """Inicia roteamento em thread separada"""
        if self.routing_thread and self.routing_thread.isRunning():
            return
        
        algorithm = self.algo_combo.currentData()
        
        # Atualizar configurações do router
        self.router.enable_3d_routing = self.enable_3d_check.isChecked()
        self.router.enable_ai_routing = self.enable_ai_check.isChecked()
        self.router.cpu_cores = self.cpu_cores_spin.value()
        self.router.grid_resolution = self.grid_resolution_spin.value()
        self.router.max_iterations = self.max_iterations_spin.value()
        
        self.routing_thread = RoutingThread(self.router, algorithm)
        self.routing_thread.progress_updated.connect(self.update_progress)
        self.routing_thread.finished.connect(self.routing_finished)
        self.routing_thread.log_message.connect(self.log)
        
        self.route_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        self.log(f"Iniciando roteamento com algoritmo: {algorithm.value}")
        self.routing_thread.start()
    
    def stop_routing(self):
        """Para o roteamento"""
        if self.routing_thread and self.routing_thread.isRunning():
            self.routing_thread.stop()
            self.log("Parando roteamento...")
    
    def routing_finished(self, success):
        """Callback quando roteamento termina"""
        self.route_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
        
        if success:
            self.log("Roteamento concluído com sucesso!")
            self.export_btn.setEnabled(True)
            self.update_statistics()
            self.update_nets_list()
            self.update_canvas()
            
            stats = self.router.get_routing_statistics()
            self.status_bar.showMessage(
                f"Roteamento concluído: {stats['routed_nets']}/{stats['total_nets']} redes ({stats['completion_rate']:.1f}%)"
            )
            
            # Show completion dialog
            QMessageBox.information(
                self, 
                "Roteamento Concluído", 
                f"Processo finalizado!\n\n"
                f"Redes roteadas: {stats['routed_nets']}/{stats['total_nets']}\n"
                f"Taxa de conclusão: {stats['completion_rate']:.1f}%\n"
                f"Total de trilhas: {stats['total_traces']}\n"
                f"Total de vias: {stats['total_vias']}\n"
                f"Comprimento total: {stats['total_length']:.2f}mm"
            )
        else:
            self.log("Roteamento falhou!")
            QMessageBox.warning(self, "Aviso", "O roteamento não foi concluído com sucesso.")
    
    def clear_routing(self):
        """Limpa roteamento atual"""
        for net in self.router.nets:
            net.routed = False
            net.traces.clear()
            net.vias.clear()
            net.length = 0.0
        
        self.update_statistics()
        self.update_nets_list()
        self.update_canvas()
        self.export_btn.setEnabled(False)
        self.log("Roteamento limpo.")
        self.status_bar.showMessage("Roteamento limpo - Pronto para nova operação")
    
    def export_results(self):
        """Exporta resultados"""
        file_path, file_type = QFileDialog.getSaveFileName(
            self,
            "Exportar Resultado",
            "",
            "DSN Files (*.dsn);;JSON Files (*.json);;KiCad Files (*.kicad_pcb);;Gerber Files (*.gerber);;All Files (*)"
        )
        
        if file_path:
            self.log(f"Exportando para: {Path(file_path).name}")
            
            if self.router.export_results(file_path):
                self.log("Exportação concluída!")
                QMessageBox.information(self, "Sucesso", f"Arquivo exportado com sucesso!\n\n{Path(file_path).name}")
                self.status_bar.showMessage(f"Arquivo exportado: {Path(file_path).name}")
            else:
                self.log("Erro na exportação!")
                QMessageBox.warning(self, "Erro", "Não foi possível exportar o arquivo.")
    
    def export_specific_format(self, format_type):
        """Exporta formato específico"""
        format_map = {
            'dsn': ("DSN Files", "*.dsn"),
            'json': ("JSON Files", "*.json"),
            'kicad': ("KiCad Files", "*.kicad_pcb"),
            'gerber': ("Gerber Files", "*.gerber")
        }
        
        if format_type not in format_map:
            return
        
        desc, ext = format_map[format_type]
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            f"Exportar {format_type.upper()}",
            "",
            f"{desc} ({ext});;All Files (*)"
        )
        
        if file_path:
            if self.router.export_results(file_path):
                QMessageBox.information(self, "Sucesso", f"Arquivo {format_type.upper()} exportado!")
            else:
                QMessageBox.warning(self, "Erro", f"Erro ao exportar {format_type.upper()}!")
    
    def run_drc(self):
        """Executa verificação de regras"""
        QMessageBox.information(
            self, 
            "Design Rule Check", 
            "Funcionalidade DRC em desenvolvimento.\nSerá implementada em versão futura."
        )
    
    def optimize_routing(self):
        """Otimiza roteamento"""
        if not any(net.routed for net in self.router.nets):
            QMessageBox.warning(self, "Aviso", "Nenhuma rede roteada para otimizar!")
            return
        
        QMessageBox.information(
            self, 
            "Otimização", 
            "Funcionalidade de otimização em desenvolvimento.\nSerá implementada em versão futura."
        )
    
    def cleanup_vias(self):
        """Limpa vias desnecessárias"""
        if not any(net.routed for net in self.router.nets):
            QMessageBox.warning(self, "Aviso", "Nenhuma rede roteada!")
            return
        
        QMessageBox.information(
            self, 
            "Limpeza de Vias", 
            "Funcionalidade de limpeza em desenvolvimento.\nSerá implementada em versão futura."
        )
    
    def zoom_in(self):
        """Zoom in no canvas"""
        self.canvas.zoom *= 1.2
        self.canvas.zoom = min(5.0, self.canvas.zoom)
        self.canvas.update()
    
    def zoom_out(self):
        """Zoom out no canvas"""
        self.canvas.zoom *= 0.8
        self.canvas.zoom = max(0.1, self.canvas.zoom)
        self.canvas.update()
    
    def fit_view(self):
        """Ajusta visualização"""
        self.canvas.zoom = 1.0
        self.canvas.pan_x = 0.0
        self.canvas.pan_y = 0.0
        self.canvas.update()
    
    def add_design_rule(self):
        """Adiciona nova regra de design"""
        dialog = DesignRuleDialog(parent=self)
        if dialog.exec_() == QDialog.Accepted:
            rule = dialog.get_rule()
            self.router.design_rules[rule.name] = rule
            self.rules_tree.clear()
            self.populate_rules_tree()
            self.log(f"Regra adicionada: {rule.name}")
    
    def edit_design_rule(self):
        """Edita regra de design selecionada"""
        current = self.rules_tree.currentItem()
        if not current or current.parent():  # Não é item raiz
            QMessageBox.warning(self, "Aviso", "Selecione uma regra para editar!")
            return
        
        rule_name = current.text(0)
        if rule_name not in self.router.design_rules:
            return
        
        rule = self.router.design_rules[rule_name]
        dialog = DesignRuleDialog(rule, self)
        if dialog.exec_() == QDialog.Accepted:
            updated_rule = dialog.get_rule()
            self.router.design_rules[rule_name] = updated_rule
            self.rules_tree.clear()
            self.populate_rules_tree()
            self.log(f"Regra editada: {rule_name}")
    
    def delete_design_rule(self):
        """Remove regra de design"""
        current = self.rules_tree.currentItem()
        if not current or current.parent():
            QMessageBox.warning(self, "Aviso", "Selecione uma regra para remover!")
            return
        
        rule_name = current.text(0)
        if rule_name == "default":
            QMessageBox.warning(self, "Aviso", "Não é possível remover a regra padrão!")
            return
        
        reply = QMessageBox.question(
            self, 
            "Confirmar Remoção", 
            f"Remover regra '{rule_name}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            del self.router.design_rules[rule_name]
            self.rules_tree.clear()
            self.populate_rules_tree()
            self.log(f"Regra removida: {rule_name}")
    
    def update_progress(self, value):
        """Atualiza barra de progresso"""
        self.progress_bar.setValue(int(value))
    
    def update_statistics(self):
        """Atualiza estatísticas na interface"""
        stats = self.router.get_routing_statistics()
        
        self.components_label.setText(str(len(self.router.components)))
        self.nets_label.setText(str(stats['total_nets']))
        self.routed_label.setText(str(stats['routed_nets']))
        self.completion_label.setText(f"{stats['completion_rate']:.1f}%")
        self.traces_label.setText(str(stats['total_traces']))
        self.vias_label.setText(str(stats['total_vias']))
        self.length_label.setText(f"{stats['total_length']:.2f} mm")
    
    def update_nets_list(self):
        """Atualiza lista de redes"""
        self.nets_list.clear()
        
        for net in self.router.nets:
            item = QTreeWidgetItem()
            item.setText(0, net.name)
            item.setText(1, "Roteada" if net.routed else "Não roteada")
            item.setText(2, str(net.priority))
            
            if net.routed:
                item.setBackground(0, QBrush(QColor(0, 128, 0, 50)))
                item.setBackground(1, QBrush(QColor(0, 128, 0, 50)))
                item.setBackground(2, QBrush(QColor(0, 128, 0, 50)))
            else:
                item.setBackground(0, QBrush(QColor(128, 0, 0, 50)))
                item.setBackground(1, QBrush(QColor(128, 0, 0, 50)))
                item.setBackground(2, QBrush(QColor(128, 0, 0, 50)))
            
            self.nets_list.addTopLevelItem(item)
    
    def update_canvas(self):
        """Atualiza canvas"""
        if hasattr(self.canvas, 'update_data'):
            visible_layers = {layer for layer, check in self.layer_checks.items() if check.isChecked()}
            self.canvas.update_data(self.router, visible_layers)
        else:
            self.canvas.update_data(self.router)
        
        self.canvas.update()
    
    def log(self, message):
        """Adiciona mensagem ao log"""
        timestamp = QTime.currentTime().toString("hh:mm:ss")
        self.log_text.append(f"[{timestamp}] {message}")
        
        # Auto-scroll
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def save_log(self):
        """Salva log em arquivo"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar Log",
            f"pcb_router_log_{int(time.time())}.txt",
            "Text Files (*.txt);;All Files (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("Advanced PCB Router v2.0 - Log System\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(self.log_text.toPlainText())
                
                QMessageBox.information(self, "Sucesso", "Log salvo com sucesso!")
                self.log(f"Log salvo: {Path(file_path).name}")
            except Exception as e:
                QMessageBox.warning(self, "Erro", f"Erro ao salvar log: {str(e)}")
    
    def show_preferences(self):
        """Mostra diálogo de preferências"""
        dialog = PreferencesDialog(self)
        dialog.exec_()
    
    def show_about(self):
        """Mostra diálogo sobre"""
        about_text = f"""
        <h2>Advanced PCB Router v2.0 Professional</h2>
        
        <p><b>Roteador automático de PCB com recursos avançados</b></p>
        
        <h3>Recursos:</h3>
        <ul>
            <li>Múltiplos algoritmos de roteamento (A*, Genético, IA)</li>
            <li>Processamento paralelo multi-core</li>
            <li>Roteamento 3D com múltiplas camadas</li>
            <li>Gerenciador avançado de regras</li>
            <li>Exportação profissional (DSN, Gerber, KiCad, JSON)</li>
            <li>Interface profissional com visualização 2D/3D</li>
        </ul>
        
        <h3>Configuração do Sistema:</h3>
        <table>
            <tr><td><b>CPU Cores:</b></td><td>{multiprocessing.cpu_count()}</td></tr>
            <tr><td><b>OpenGL:</b></td><td>{'Disponível' if HAS_OPENGL else 'Não disponível (usando 2D)'}</td></tr>
            <tr><td><b>Renderização:</b></td><td>{'3D OpenGL' if HAS_OPENGL else '2D Otimizada'}</td></tr>
        </table>
        
        <p><b>Desenvolvido para uso profissional em design de PCBs.</b></p>
        
        <p><i>Advanced PCB Router v2.0 Professional<br/>
        Sistema de Roteamento Automático Avançado</i></p>
        """
        
        QMessageBox.about(self, "Sobre Advanced PCB Router v2.0", about_text)
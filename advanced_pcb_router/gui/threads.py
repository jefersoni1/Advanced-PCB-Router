"""
Threads para execução em background
"""

from PyQt5.QtCore import QThread, pyqtSignal, QTimer

from core.router_engine import AdvancedPCBRouter
from core.data_structures import RoutingAlgorithm

class RoutingThread(QThread):
    progress_updated = pyqtSignal(float)
    log_message = pyqtSignal(str)
    finished = pyqtSignal(bool)
    
    def __init__(self, router, algorithm):
        super().__init__()
        self.router = router
        self.algorithm = algorithm
        self.should_stop = False
    
    def run(self):
        """Executa roteamento em thread separada"""
        try:
            self.log_message.emit("Iniciando processamento paralelo...")
            
            # Monitor de progresso em thread separada
            progress_timer = QTimer()
            progress_timer.timeout.connect(self.update_progress)
            progress_timer.start(100)  # Update every 100ms
            
            # Executar roteamento
            success = self.router.route_all_nets_parallel(self.algorithm)
            
            progress_timer.stop()
            self.progress_updated.emit(100.0)
            
            if success:
                self.log_message.emit("Processamento concluído com sucesso!")
            else:
                self.log_message.emit("Processamento falhou!")
            
            self.finished.emit(success)
            
        except Exception as e:
            self.log_message.emit(f"Erro no roteamento: {str(e)}")
            self.finished.emit(False)
    
    def update_progress(self):
        """Atualiza progresso do roteamento"""
        if not self.should_stop:
            self.progress_updated.emit(self.router.routing_progress)
    
    def stop(self):
        """Para a thread"""
        self.should_stop = True
        self.router.is_routing = False
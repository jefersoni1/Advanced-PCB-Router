"""
Canvas para visualização da PCB
"""

from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QPointF, QRectF
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QLinearGradient, QFont

from core.data_structures import LayerType

class PCBCanvas2D(QWidget):
    """Canvas 2D para visualização PCB"""
    
    def __init__(self):
        super().__init__()
        self.router_data = None
        self.visible_layers = set()
        self.zoom = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.setMinimumSize(800, 600)
        self.last_pos = None
        
        # Enable mouse tracking
        self.setMouseTracking(True)
    
    def paintEvent(self, event):
        """Renderiza PCB em 2D"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Background gradient
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(25, 25, 25))
        gradient.setColorAt(1, QColor(35, 35, 35))
        painter.fillRect(self.rect(), QBrush(gradient))
        
        # Debug: mostrar informações sobre os dados
        if not self.router_data:
            painter.setPen(QPen(Qt.white, 2))
            painter.drawText(self.rect(), Qt.AlignCenter, 
                           "Nenhum dado carregado\n\nCarregue um arquivo DSN")
            return
        
        if not self.router_data.components:
            painter.setPen(QPen(Qt.white, 2))
            painter.drawText(self.rect(), Qt.AlignCenter, 
                           f"Dados carregados mas sem componentes\n\nComponentes: {len(self.router_data.components)}\nRedes: {len(self.router_data.nets)}")
            return
        
        # Setup coordinate system
        painter.translate(self.width() / 2, self.height() / 2)
        painter.scale(self.zoom * 4, self.zoom * 4)
        painter.translate(self.pan_x, self.pan_y)
        
        # Draw grid
        self.draw_grid(painter)
        
        # Draw board outline
        self.draw_board_outline(painter)
        
        # Draw components
        self.draw_components(painter)
        
        # Draw traces by layer
        self.draw_traces(painter)
        
        # Draw component labels
        self.draw_labels(painter)
    
    def draw_grid(self, painter):
        """Desenha grid de fundo"""
        painter.setPen(QPen(QColor(60, 60, 60, 100), 0.05))
        
        # Grid lines
        for x in range(-60, 61, 5):
            painter.drawLine(x, -50, x, 50)
        for y in range(-50, 51, 5):
            painter.drawLine(-60, y, 60, y)
        
        # Major grid
        painter.setPen(QPen(QColor(80, 80, 80, 150), 0.1))
        for x in range(-60, 61, 25):
            painter.drawLine(x, -50, x, 50)
    
    def draw_board_outline(self, painter):
        """Desenha contorno da placa"""
        # PCB substrate
        painter.setBrush(QBrush(QColor(0, 80, 0, 180)))
        painter.setPen(QPen(QColor(0, 120, 0), 0.3))
        painter.drawRect(-50, -40, 100, 80)
        
        # Board edge
        painter.setBrush(QBrush())
        painter.setPen(QPen(QColor(255, 255, 255, 200), 0.2))
        painter.drawRect(-50, -40, 100, 80)
    
    def draw_components(self, painter):
        """Desenha componentes"""
        for comp in self.router_data.components:
            painter.save()
            painter.translate(comp.x - 50, comp.y - 40)
            painter.rotate(comp.rotation)
            
            # Component body with gradient
            gradient = QLinearGradient(-comp.width/2, -comp.height/2, comp.width/2, comp.height/2)
            gradient.setColorAt(0, QColor(80, 80, 80))
            gradient.setColorAt(1, QColor(60, 60, 60))
            
            painter.setBrush(QBrush(gradient))
            painter.setPen(QPen(QColor(120, 120, 120), 0.2))
            
            # Usar QRectF para coordenadas float
            rect = QRectF(-comp.width/2, -comp.height/2, comp.width, comp.height)
            painter.drawRoundedRect(rect, 0.5, 0.5)
            
            # Component pins with metallic look
            painter.setBrush(QBrush(QColor(255, 215, 0, 200)))  # Gold color
            painter.setPen(QPen(QColor(255, 235, 59), 0.1))
            
            for pin in comp.pins:
                rel_x = pin.x - comp.x
                rel_y = pin.y - comp.y
                painter.drawEllipse(QPointF(rel_x, rel_y), 0.4, 0.4)
                
                # Pin highlight
                painter.setBrush(QBrush(QColor(255, 245, 157, 100)))
                painter.drawEllipse(QPointF(rel_x, rel_y), 0.2, 0.2)
            
            painter.restore()
    
    def draw_traces(self, painter):
        """Desenha trilhas por camada"""
        layer_colors = {
            LayerType.TOP_COPPER: QColor(0, 255, 0, 200),      # Green
            LayerType.BOTTOM_COPPER: QColor(0, 100, 255, 200), # Blue
            LayerType.INNER_1: QColor(255, 165, 0, 200),       # Orange
            LayerType.INNER_2: QColor(255, 0, 255, 200),       # Magenta
        }
        
        for net in self.router_data.nets:
            if not net.routed:
                continue
            
            # Draw traces
            for trace in net.traces:
                if hasattr(self, 'visible_layers') and trace.layer not in self.visible_layers:
                    continue
                
                color = layer_colors.get(trace.layer, QColor(0, 255, 0, 200))
                painter.setPen(QPen(color, max(0.3, trace.width * 2)))
                
                start_point = QPointF(trace.start_x - 50, trace.start_y - 40)
                end_point = QPointF(trace.end_x - 50, trace.end_y - 40)
                
                painter.drawLine(start_point, end_point)
                
                # Connection points
                painter.setBrush(QBrush(QColor(255, 0, 0, 180)))
                painter.setPen(QPen(Qt.red, 0.1))
                painter.drawEllipse(start_point, 0.6, 0.6)
                painter.drawEllipse(end_point, 0.6, 0.6)
            
            # Draw vias
            painter.setBrush(QBrush(QColor(200, 200, 200, 200)))
            painter.setPen(QPen(QColor(150, 150, 150), 0.2))
            
            for via in net.vias:
                via_point = QPointF(via.x - 50, via.y - 40)
                painter.drawEllipse(via_point, via.size, via.size)
                
                # Via drill hole
                painter.setBrush(QBrush(QColor(0, 0, 0)))
                painter.drawEllipse(via_point, via.drill, via.drill)
    
    def draw_labels(self, painter):
        """Desenha labels dos componentes"""
        painter.setPen(QPen(QColor(255, 255, 0, 220), 0.1))
        painter.setFont(QFont("Arial", 1, QFont.Bold))
        
        for comp in self.router_data.components:
            painter.save()
            painter.translate(comp.x - 50, comp.y - 40)
            
            # Component reference
            painter.drawText(QPointF(-1, -comp.height/2 - 1), comp.name)
            
            # Package type (smaller)
            painter.setFont(QFont("Arial", 6))

            font = QFont("Arial")
            font.setPointSizeF(0.6)
            painter.setFont(font)
            painter.setPen(QPen(QColor(200, 200, 200, 180), 0.05))
            painter.drawText(QPointF(-1, comp.height/2 + 1.5), comp.package)
            
            painter.restore()
    
    def update_data(self, router_data, visible_layers=None):
        """Atualiza dados para renderização"""
        self.router_data = router_data
        if visible_layers is not None:
            self.visible_layers = visible_layers
        else:
            self.visible_layers = set(LayerType)  # Show all layers by default
        self.update()  # Força o redesenho
    
    def mousePressEvent(self, event):
        """Manipula clique do mouse"""
        if event.button() == Qt.LeftButton:
            self.last_pos = event.pos()
            self.setCursor(Qt.ClosedHandCursor)
    
    def mouseMoveEvent(self, event):
        """Manipula movimento do mouse"""
        if event.buttons() & Qt.LeftButton and self.last_pos:
            dx = (event.x() - self.last_pos.x()) / (self.zoom * 4)
            dy = (event.y() - self.last_pos.y()) / (self.zoom * 4)
            
            self.pan_x += dx
            self.pan_y += dy
            
            self.last_pos = event.pos()
            self.update()
    
    def mouseReleaseEvent(self, event):
        """Manipula liberação do mouse"""
        if event.button() == Qt.LeftButton:
            self.setCursor(Qt.ArrowCursor)
    
    def wheelEvent(self, event):
        """Manipula scroll do mouse para zoom"""
        delta = event.angleDelta().y()
        zoom_factor = 1.15 if delta > 0 else 0.87
        
        old_zoom = self.zoom
        self.zoom *= zoom_factor
        self.zoom = max(0.1, min(8.0, self.zoom))
        
        # Zoom to cursor position
        if old_zoom != self.zoom:
            mouse_pos = event.pos()
            center_x = self.width() / 2
            center_y = self.height() / 2
            
            # Adjust pan to zoom towards cursor
            zoom_ratio = self.zoom / old_zoom
            self.pan_x = (self.pan_x * zoom_ratio) + (mouse_pos.x() - center_x) * (1 - zoom_ratio) / (self.zoom * 4)
            self.pan_y = (self.pan_y * zoom_ratio) + (mouse_pos.y() - center_y) * (1 - zoom_ratio) / (self.zoom * 4)
        
        self.update()


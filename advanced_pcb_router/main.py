#!/usr/bin/env python3
"""
Ponto de entrada principal do Advanced PCB Router
"""

import sys
import os
import multiprocessing

# Adiciona o diretório atual ao path para imports absolutos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# PyQt5 imports with error handling
try:
    from PyQt5.QtWidgets import QApplication, QMessageBox
    from PyQt5.QtCore import QTimer, QTime, Qt
    from PyQt5.QtGui import QPalette, QColor, QBrush
    HAS_PYQT5 = True
except ImportError as e:
    print(f"ERRO: PyQt5 não instalado. {e}")
    print("Execute: pip install PyQt5")
    HAS_PYQT5 = False

# Restante do código permanece igual...
from gui.main_window import AdvancedPCBRouterGUI

def main():
    """Função principal com inicialização robusta"""
    if not HAS_PYQT5:
        print("ERRO: PyQt5 não instalado!")
        print("Execute: pip install PyQt5")
        input("Pressione Enter para sair...")
        return 1
    
    try:
        # Create application with error handling
        app = QApplication(sys.argv)
        app.setApplicationName("Advanced PCB Router")
        app.setApplicationVersion("2.0 Professional")
        app.setOrganizationName("PCB Tools Pro")
        
        # Prevent app from closing when dialogs close
        app.setQuitOnLastWindowClosed(True)
        
        # Set modern style
        app.setStyle('Fusion')
        
        # Professional dark theme
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(53, 53, 53))
        palette.setColor(QPalette.WindowText, Qt.white)
        palette.setColor(QPalette.Base, QColor(25, 25, 25))
        palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
        palette.setColor(QPalette.Text, Qt.white)
        palette.setColor(QPalette.Button, QColor(53, 53, 53))
        palette.setColor(QPalette.ButtonText, Qt.white)
        palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
        palette.setColor(QPalette.HighlightedText, Qt.black)
        palette.setColor(QPalette.BrightText, Qt.red)
        palette.setColor(QPalette.Link, QColor(42, 130, 218))
        app.setPalette(palette)
        
        # Create main window
        print("Iniciando Advanced PCB Router v2.0...")
        window = AdvancedPCBRouterGUI()
        
        # Show window
        window.show()
        window.raise_()
        window.activateWindow()
        
        print("Interface carregada com sucesso!")
        
        # Welcome message with system info
        def show_welcome():
            try:
                cpu_info = f"CPU Cores: {multiprocessing.cpu_count()}"
                opengl_info = "Renderização: 2D (Otimizada)" if not HAS_OPENGL else "Renderização: 3D OpenGL"
                
                window.log("Advanced PCB Router v2.0 Professional")
                window.log(f"{cpu_info}")
                window.log(f"{opengl_info}")
                window.log("Sistema pronto para uso!")
                window.log("Carregue um arquivo DSN para começar")
                
                # Show welcome dialog
                welcome_msg = f"""
                <h2>Advanced PCB Router v2.0</h2>
                <p><b>Sistema Inicializado com Sucesso!</b></p>
                <table>
                <tr><td><b>CPU Cores:</b></td><td>{multiprocessing.cpu_count()}</td></tr>
                <tr><td><b>Renderização:</b></td><td>{'3D OpenGL' if HAS_OPENGL else '2D Otimizada'}</td></tr>
                <tr><td><b>Status:</b></td><td>Pronto</td></tr>
                </table>
                <p>Carregue um arquivo DSN para começar o roteamento!</p>
                """
                
                QMessageBox.information(window, "Advanced PCB Router", welcome_msg)
                
            except Exception as e:
                print(f"Erro no welcome: {e}")
        
        # Show welcome after window is displayed
        QTimer.singleShot(1000, show_welcome)
        
        # Start event loop
        print("Aplicação rodando...")
        return app.exec_()
        
    except Exception as e:
        print(f"ERRO FATAL: {e}")
        import traceback
        traceback.print_exc()
        input("Pressione Enter para sair...")
        return 1

if __name__ == "__main__":
    sys.exit(main())
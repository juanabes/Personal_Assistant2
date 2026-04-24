import datetime
import webbrowser
import speech_recognition as sr
import pyttsx3
import os

class AsistentePersonal:
    """Clase base del asistente"""
    def __init__(self):
        self.nombre = "Asistente"
        self.recordatorios = []
    
    def procesar(self, entrada):
        entrada = entrada.lower().strip()
        
        # Saludos
        if entrada in ["hola", "buenas", "hey", "hola asistente"]:
            return f"¡Hola! Soy {self.nombre}, tu asistente. ¿En qué te ayudo?"
        
        elif "como estas" in entrada:
            return "¡Excelente! Listo para ayudarte."
        
        # Hora
        elif "hora" in entrada:
            ahora = datetime.datetime.now()
            return f"Son las {ahora.hour}:{ahora.minute:02d}"
        
        # Fecha
        elif "fecha" in entrada or "que dia es" in entrada:
            hoy = datetime.datetime.now()
            return f"Hoy es {hoy.day} de {hoy.strftime('%B')} de {hoy.year}"
        
        # Recordatorios
        elif "recordatorio" in entrada:
            # Extraer texto después de "recordatorio"
            tarea = entrada.replace("recordatorio", "").strip()
            if tarea and tarea != "recordatorio":
                self.recordatorios.append(tarea)
                return f"Ok, recordaré: {tarea}"
            return "¿Qué quieres que recuerde? Dilo después de 'recordatorio'"
        
        elif "recordatorios" in entrada or "mis recordatorios" in entrada:
            if self.recordatorios:
                lista = "\n".join([f"• {r}" for r in self.recordatorios])
                return f"Tus recordatorios:\n{lista}"
            return "No tienes recordatorios aún."
        
        elif "eliminar recordatorio" in entrada or "borrar recordatorio" in entrada:
            if self.recordatorios:
                self.recordatorios.pop()
                return "Eliminé el último recordatorio"
            return "No hay recordatorios para eliminar"
        
        # Abrir programas/web
        elif "abrir google" in entrada:
            webbrowser.open("https://www.google.com")
            return "Abriendo Google"
        
        elif "abrir youtube" in entrada:
            webbrowser.open("https://www.youtube.com")
            return "Abriendo YouTube"
        
        elif "abrir github" in entrada:
            webbrowser.open("https://www.github.com")
            return "Abriendo GitHub"
        
        elif "abrir calculadora" in entrada:
            os.system("calc" if os.name == "nt" else "gnome-calculator")
            return "Abriendo calculadora"
        
        # Información del sistema
        elif "tu nombre" in entrada:
            return f"Me llamo {self.nombre}"
        
        # Ayuda
        elif "ayuda" in entrada or "que puedes hacer" in entrada or "comandos" in entrada:
            return """Puedo hacer estas cosas:
• Decir la hora y fecha
• Guardar recordatorios
• Abrir Google, YouTube, GitHub
• Abrir la calculadora
• Responder saludos
Escribe o di lo que necesites"""
        
        # Despedida
        elif any(palabra in entrada for palabra in ["adios", "chao", "hasta luego", "salir", "terminar"]):
            return f"¡Hasta luego! Fue un placer ayudarte."
        
        else:
            return f"No entendí '{entrada}'. Di 'ayuda' para ver qué puedo hacer." + \
                   "\nO prueba: hora, fecha, chiste, recordatorio [algo]"
    
    def ejecutar(self):
        """Versión por texto (consola)"""
        print(f"\n🤖 {self.nombre} iniciado. Escribe 'adios' para salir.\n")
        print("🤖 Escribe 'ayuda' para ver los comandos disponibles\n")
        while True:
            usuario = input("Tú: ")
            respuesta = self.procesar(usuario)
            print(f"🤖 {self.nombre}: {respuesta}")
            if any(palabra in usuario.lower() for palabra in ["adios", "chao", "hasta luego", "salir"]):
                break


class AsistenteConVoz(AsistentePersonal):
    """Versión con entrada/salida por voz"""
    def __init__(self):
        super().__init__()
        try:
            # Motor de voz
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)  # velocidad de habla
            self.engine.setProperty('volume', 0.9)  # volumen (0-1)
            
            # Obtener voces disponibles
            voices = self.engine.getProperty('voices')
            # Intentar usar voz en español si está disponible
            for voice in voices:
                if 'spanish' in voice.name.lower() or 'español' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
            
            print("✅ Motor de voz inicializado")
        except Exception as e:
            print(f"⚠️ Error con pyttsx3: {e}")
            print("La voz podría no funcionar correctamente")
        
        # Reconocedor de voz
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Ajustar para ruido ambiental
        print("🔧 Calibrando micrófono...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        print("✅ Micrófono listo")
    
    def hablar(self, texto):
        """Convierte texto a voz"""
        print(f"🤖 {self.nombre}: {texto}")
        try:
            self.engine.say(texto)
            self.engine.runAndWait()
        except Exception as e:
            print(f"⚠️ Error al hablar: {e}")
    
    def escuchar(self):
        """Escucha y convierte voz a texto"""
        with self.microphone as source:
            print("\n🎤 Escuchando... (di algo)")
            try:
                # Escuchar con timeout de 5 segundos
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                print("🔄 Procesando...")
                
                # Usar Google Speech Recognition (requiere internet)
                texto = self.recognizer.recognize_google(audio, language='es-ES')
                print(f"📝 Tú has dicho: {texto}")
                return texto.lower()
                
            except sr.WaitTimeoutError:
                print("⏰ No te escuché (timeout)")
                return ""
            except sr.UnknownValueError:
                print("❓ No entendí lo que dijiste")
                return ""
            except sr.RequestError as e:
                print(f"🌐 Error de conexión con servicio de voz: {e}")
                return "error_conexion"
            except Exception as e:
                print(f"⚠️ Error inesperado: {e}")
                return ""
    
    def ejecutar_con_voz(self):
        """Bucle principal del asistente por voz"""
        print("\n" + "="*50)
        print("🎙️ ASISTENTE POR VOZ INICIADO 🎙️")
        print("="*50)
        print("Di 'ayuda' para ver comandos")
        print("Di 'adios' para salir")
        print("="*50 + "\n")
        
        # Saludo inicial
        self.hablar(f"Hola, soy {self.nombre}. ¿En qué puedo ayudarte?")
        
        while True:
            entrada = self.escuchar()
            
            # Manejar errores de conexión
            if entrada == "error_conexion":
                self.hablar("Tengo problemas de conexión con el servicio de voz. Por favor verifica tu internet.")
                continue
            
            # Si no se entendió nada, continuar
            if not entrada:
                # Opcional: decir "no te escuché" cada 3 intentos fallidos
                continue
            
            # Procesar el comando
            respuesta = self.procesar(entrada)
            self.hablar(respuesta)
            
            # Salir si dijo adiós
            if any(palabra in entrada for palabra in ["adios", "chao", "hasta luego", "salir", "terminar"]):
                break
        
        print("\n👋 Asistente finalizado")


def main():
    """Menú principal para elegir modo"""
    print("🎯 SELECCIONA MODO DE EJECUCIÓN:")
    print("1. Modo texto (escribe comandos)")
    print("2. Modo voz (habla con el asistente)")
    print("3. Modo voz con depuración (muestra más detalles)")
    
    opcion = input("\nElige (1/2/3): ").strip()
    
    if opcion == "1":
        print("\n📝 MODO TEXTO")
        asistente = AsistentePersonal()
        asistente.ejecutar()
    
    elif opcion == "2":
        print("\n🎙️ MODO VOZ")
        asistente_voz = AsistenteConVoz()
        asistente_voz.ejecutar_con_voz()
    
    elif opcion == "3":
        print("\n🔧 MODO VOZ CON DEPURACIÓN")
        import logging
        logging.basicConfig(level=logging.DEBUG)
        asistente_voz = AsistenteConVoz()
        asistente_voz.ejecutar_con_voz()
    
    else:
        print("Opción no válida. Ejecutando modo texto por defecto...")
        asistente = AsistentePersonal()
        asistente.ejecutar()


if __name__ == "__main__":
    main()
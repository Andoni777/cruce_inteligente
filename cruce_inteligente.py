#!/usr/bin/env python3
import RPi.GPIO as GPIO
from time import sleep
import multiprocessing
import time
from queue import Queue
from threading import Event, Thread, Timer
GPIO.setmode(GPIO.BCM)
from gpiozero import Buzzer, Button, LED, LightSensor
import smbus # para usar el digital light sensor


#declaracion de pines
ledCocheRojo = LED(17)
ledCocheAmbar = LED(27)
ledCocheVerde = LED(22)

ledPeatonRojo = LED(23)
ledPeatonVerde = LED(24)

botonPeatonIzq = 5
botonPeatonDer = 6
# Configurar botón como entrada con pull-up
GPIO.setup(botonPeatonIzq, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(botonPeatonDer, GPIO.IN, pull_up_down=GPIO.PUD_UP)

buzzer = Buzzer(16)

# Configuración del sensor de luz

TSL2561_ADDR = 0x29
bus = smbus.SMBus(1) # para usar el digital light sensor

def iniciar_sensor():
    bus.write_byte_data(TSL2561_ADDR, 0x80, 0x03)
    bus.write_byte_data(TSL2561_ADDR, 0x81, 0x02)
    time.sleep(0.5)

def leer_luz():
    data0 = bus.read_i2c_block_data(TSL2561_ADDR, 0xAC, 2)
    data1 = bus.read_i2c_block_data(TSL2561_ADDR, 0xAE, 2)
    ch0 = data0[1] * 256 + data0[0]
    ch1 = data1[1] * 256 + data1[0]
    return ch0, ch1 # devuelce la luz total y la luz infrarroja


def proceso_luz():
    try:
        while True:
            luz_total, infrarrojo = leer_luz()
            luz_visible = luz_total - infrarrojo
            if luz_visible < 200:   # umbral para considerar que es de noche
                print(f"Luz total: {luz_total} | Infrarrojo: {infrarrojo} | Visible: {luz_visible} -> Es de noche")
            else:
                print(f"Luz total: {luz_total} | Infrarrojo: {infrarrojo} | Visible: {luz_visible} -> Es de dia")
            sleep(2.5)
    except KeyboardInterrupt:
        print("\nLectura detenida.")


variable_botones = False  # Variable global para controlar el estado del botón
def boton_presionado(canal):
    global variable_botones
    if leer_luz()[0] - leer_luz()[1] < 200:  # condición para detectar si es de noche
        print("Botón presionado, pero es de noche. No se activará el cruce.")
        return  # Salir de la función si es de noche
    if variable_botones == False:  
        
        variable_botones = True
        print("Botón presionado. Contador:", variable_botones)
    else:
        print("Ya esta Pulsaso, Contador En CoolDown espere")

GPIO.add_event_detect(botonPeatonIzq, GPIO.FALLING, callback=boton_presionado, bouncetime=300)
GPIO.add_event_detect(botonPeatonDer, GPIO.FALLING, callback=boton_presionado, bouncetime=300)

def coche_si_persona_no():
    print("Coche Si Persona No")
    ledCocheVerde.on()
    ledCocheAmbar.off()
    ledCocheRojo.off()
    ledPeatonRojo.on()
    ledPeatonVerde.off()
    sleep(1)

def cocheSiPrecaucionPersonaNo():
    print("Coche Si Precaucion Persona No")
    ledCocheVerde.off()
    for i in range(5):
        ledCocheAmbar.on()
        sleep(0.5)
        ledCocheAmbar.off()
        sleep(0.5)

def cocheNoPersonaNo():
    print("Coche No Persona No")
    ledCocheAmbar.off()
    ledCocheRojo.on()
    sleep(3)

def proceso_cocheNoPersonaSi():
    print("Coche No Persona Si")
    ledCocheVerde.off()
    ledCocheAmbar.off()
    ledCocheRojo.on()
    ledPeatonRojo.off()
    ledPeatonVerde.on()

    sleep(2)
    for i in range(3):
        ledPeatonVerde.on()
        sleep(0.5)
        ledPeatonVerde.off()
        sleep(0.5)   

def proceso_buzzer_sonido():
    for i in range(5):
        buzzer.on()
        sleep(0.4)
        buzzer.off()
        sleep(0.6)
    
def cocheNoPersonaNoFinal():
    print("Coche No Persona No Final")
    ledPeatonVerde.off()
    ledPeatonRojo.on()
    sleep(1)

def modo_nocturnidad():
    print("Modo Noche Activado")
    
    ledCocheVerde.off()
    ledCocheAmbar.on()
    ledCocheRojo.off()
    ledPeatonRojo.off()
    ledPeatonVerde.off()
    sleep(0.4)
    ledCocheAmbar.off()
    sleep(0.4)

def main():
    global variable_botones
    iniciar_sensor()
    proceso_noche = multiprocessing.Process(target=proceso_luz)

    proceso_noche.start()  # Iniciar el proceso de lectura de luz en segundo plano
    print("Proceso de lectura de luz iniciado en segundo plano.")
    
    try:
        while True:

            if (leer_luz()[0] - leer_luz()[1] < 200):  # condición para detectar si es de noche
                modo_nocturnidad()
            else:
                coche_si_persona_no()
                
            if (variable_botones == True):  # condición para detectar si han pulsado un boton
                
                proceso_semaforo = multiprocessing.Process(target=proceso_cocheNoPersonaSi)
                proceso_zumbador = multiprocessing.Process(target=proceso_buzzer_sonido)
                
                cocheSiPrecaucionPersonaNo()

                cocheNoPersonaNo()

                # Iniciar los procesos para el cruce de peatones y el sonido del buzzer
                proceso_semaforo.start()
                proceso_zumbador.start()

                print("Procesos iniciados para el cruce de peatones y el sonido del buzzer")

                proceso_semaforo.join()  # Esperar a que el proceso del semáforo termine
                proceso_zumbador.join()  # Esperar a que el proceso del buzzer termine 

                print("Procesos completados para el cruce de peatones y el sonido del buzzer")

                cocheNoPersonaNoFinal()
                coche_si_persona_no()
                print("Contador En CoolDown espere 10s")
                sleep(10)  # Pequeña pausa para evitar rebotes
                variable_botones = 0  # Reiniciar el contador después de que la persona haya cruzado
                print("Contador Reiniciado:", variable_botones)

            else: 
                print("Es de noche, el semáforo estara en ambar.")

            
    except KeyboardInterrupt:
        print("Programa interrumpido por el usuario.")

    finally:
        ledCocheVerde.off()
        ledCocheAmbar.off()
        ledCocheRojo.off()
        ledPeatonRojo.off()
        ledPeatonVerde.off()
        buzzer.off() 
        proceso_noche.terminate()  # Terminar el proceso de lectura de luz  
      
if __name__ == "__main__":
    main()

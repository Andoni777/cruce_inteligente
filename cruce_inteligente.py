#!/usr/bin/env python3
import RPi.GPIO as GPIO
from time import sleep
import multiprocessing
import time
from queue import Queue
from threading import Event, Thread, Timer
GPIO.setmode(GPIO.BCM)
from gpiozero import Buzzer, Button, LED, LightSensor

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

contador = 0

buzzer = Buzzer(16)
sensorLuz = LightSensor(18)

def boton_presionado(canal):
    global contador
    if contador == 0:  
        
        contador = 1
        print("Botón presionado. Contador:", contador)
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
    sleep(2)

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

def hilo_ldr():
    while True:
        print("Valor del sensor de luz:", sensorLuz.value)
        sleep(0.5)

def main():
    global contador
    hilo_ldr()
    try:
        while True:
           
            coche_si_persona_no()
            
            if (contador == 1):  # condición para detectar si hay una persona esperando
                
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
                contador = 0  # Reiniciar el contador después de que la persona haya cruzado
                print("Contador Reiniciado:", contador)
            
    except KeyboardInterrupt:
        print("Programa interrumpido por el usuario.")

    finally:
        ledCocheVerde.off()
        ledCocheAmbar.off()
        ledCocheRojo.off()
        ledPeatonRojo.off()
        ledPeatonVerde.off()
        buzzer.off()   
      
if __name__ == "__main__":
    main()

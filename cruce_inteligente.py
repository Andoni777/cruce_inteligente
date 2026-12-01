#!/usr/bin/env python3
import RPi.GPIO as GPIO
from gpiozero import LED, Buzzer
from time import sleep
import multiprocessing
import threading

GPIO.setmode(GPIO.BCM)

# Declaracion de pines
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

# Variable globales de los procesos
proceso_zumbador = None
proceso_noche = None

def boton_presionado(canal):
    global contador
    if contador == 0:  
        contador = 1
        print("Botón presionado. Contador:", contador)
    else:
        print("Ya esta Pulsado, Contador En CoolDown espere")

GPIO.add_event_detect(botonPeatonIzq, GPIO.FALLING, callback=boton_presionado, bouncetime=300)
GPIO.add_event_detect(botonPeatonDer, GPIO.FALLING, callback=boton_presionado, bouncetime=300)


def cocheSiPrecaucionPersonaNo():
    ledCocheVerde.off()
    global proceso_noche
    proceso_noche = multiprocessing.Process(target=modo_noche)
    proceso_noche.start()

def modo_noche():
    while True:
        ledCocheAmbar.on()
        sleep(0.5)
        ledCocheAmbar.off()
        sleep(0.5)

def cocheNoPersonaNo():
    ledCocheAmbar.off()
    ledCocheRojo.on()
    sleep(3)

def cocheNoPersonaSi():
    ledCocheVerde.off()
    ledCocheAmbar.off()
    hilo_coche_rojo = threading.Thread(target=tarea_hilo_coche_rojo)
    hilo_coche_rojo.start()
    ledPeatonRojo.off()
    hilo_peaton_verde = threading.Thread(target=tarea_hilo_peaton_verde)
    hilo_peaton_verde.start()
    sleep(2)
    hilo_coche_rojo.join()
    hilo_peaton_verde.join()

def zumbador():
    ledPeatonRojo.off()
    while True:
        ledPeatonVerde.on()
        buzzer.on()
        sleep(0.5)
        ledPeatonVerde.off()
        buzzer.off()
        sleep(0.5) 

def cocheNoPersonaSiPrisa():    
    global proceso_zumbador
    proceso_zumbador = multiprocessing.Process(target=zumbador)
    proceso_zumbador.start()

def coche_si_persona_no():
   
        
    ledCocheVerde.on()
    ledCocheAmbar.off()
    ledCocheRojo.off()
    ledPeatonRojo.on()
    ledPeatonVerde.off()
    sleep(2)
     
def cocheNoPersonaNoFinal():
    ledPeatonVerde.off()
    ledPeatonRojo.on()
    sleep(3)

def tarea_hilo_coche_rojo():
    ledCocheRojo.on()
    

def tarea_hilo_peaton_verde():
    ledPeatonVerde.on()

def main():
    global contador
    try:
        while True:
            coche_si_persona_no()

            if (contador == 1):  
                
                cocheSiPrecaucionPersonaNo()
                cocheNoPersonaNo()
                cocheNoPersonaSi()
                cocheNoPersonaSiPrisa()
                cocheNoPersonaNoFinal()
                coche_si_persona_no()
                print("Contador En CoolDown espere 15s")
                sleep(15)  
                contador = 0  
                print("Contador Reiniciado:", contador)
            
    except KeyboardInterrupt:
        print("Programa interrumpido por el usuario.")

    finally:
        global proceso_zumbador
        if proceso_zumbador is not None and proceso_zumbador.is_alive():
            proceso_zumbador.terminate()
        ledCocheVerde.off()
        ledCocheAmbar.off()
        ledCocheRojo.off()
        ledPeatonRojo.off()
        ledPeatonVerde.off()
        GPIO.cleanup()

if __name__ == "__main__":
    main()
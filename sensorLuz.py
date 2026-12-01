import time
import board
import busio
import adafruit_tsl2561


def inicializar_sensor(direccion: int = 0x29) -> adafruit_tsl2561.TSL2561:
    """Inicializa el bus I2C y configura el sensor Grove TSL2561."""
    i2c = busio.I2C(board.SCL, board.SDA)
    sensor = adafruit_tsl2561.TSL2561(i2c, address=direccion)

    sensor.enabled = True
    time.sleep(1)

    # Ajustes de sensibilidad:
    # gain: 0 = 1x (luz normal/exterior), 1 = 16x (poca luz)
    # integration_time: 0 = 13.7ms, 1 = 101ms, 2 = 402ms
    sensor.gain = 0
    sensor.integration_time = 1
    return sensor


def leer_luz(sensor: adafruit_tsl2561.TSL2561) -> dict:
    """Obtiene los valores de lux, banda ancha e infrarrojo."""
    return {
        "lux": sensor.lux,
        "banda_ancha": sensor.broadband,
        "infrarrojo": sensor.infrared,
    }


def main() -> None:
    try:
        sensor = inicializar_sensor(direccion=0x29)
    except ValueError:
        print("Error: No se detectó el sensor en 0x29. Revisa el cableado e I2C.")
        return

    print("Iniciando lectura del sensor (pulsa Ctrl+C para detener)...")

    try:
        while True:
            datos = leer_luz(sensor)

            if datos["lux"] is not None:
                print(
                    f"Luz: {datos['lux']:.2f} lux | "
                    f"Banda ancha: {datos['banda_ancha']} | "
                    f"IR: {datos['infrarrojo']}"
                )
            else:
                print("Sensor saturado: demasiada luz para la configuración actual.")

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nDeteniendo programa...")
    finally:
        sensor.enabled = False
        print("Sensor apagado correctamente.")


if __name__ == "__main__":
    main()

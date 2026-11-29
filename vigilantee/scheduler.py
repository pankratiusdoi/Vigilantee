from apscheduler.schedulers.blocking import BlockingScheduler

from .tracker import ejecutar


def main() -> None:
    scheduler = BlockingScheduler(timezone="Europe/Madrid")
    scheduler.add_job(
        ejecutar,
        trigger="cron",
        day_of_week="mon",
        hour=9,
        minute=0,
        args=["config/productos.json"],
        id="vigilantee_semanal",
        max_instances=1,
    )
    print("Vigilantee activo: scraping cada lunes a las 09:00 (Europe/Madrid). Ctrl+C para salir.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Planificador detenido.")


if __name__ == "__main__":
    main()

from pybricks.hubs import PrimeHub
from pybricks.tools import wait

hub = PrimeHub()
print("Erfolgreich verbunden: Hub ist erreichbar!")
hub.speaker.beep(500, 200) # Kurzer Piepton als Signal
wait(500)

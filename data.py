import requests
import time
import datetime
import os
from dotenv import load_dotenv
import logging
import base64


class DataGrab:
    def __init__(self):
        # Indlæs API logins og lave listerne til data
        load_dotenv(dotenv_path=".env")
        self.link = os.environ.get("link")
        self.email = os.environ.get("email")
        self.alertlist = []
        self.incidentlist = []
        self.ioclist = []
        # Opret en statuslinje, der viser hvor langt programmet er nået
        self.bar_length = 30

        # Tidsstempel, som giver os hvornår hvores data blev indsamlet.
        self.timestamp = datetime.datetime.now().strftime("%d, %m. %Y %H:%M:%S")

    def get_token(self):
        # Få en Token til at få adgang til API
        try:
            self.token = requests.post(f"{self.link}/api/auth/token", json={"email": self.email}).json()["token"]
        except Exception as e:
            logging.error(f"[Key Error] {e}")

    def get_incidents(self):
        """
        Henter alle incidents fra vores API.
        Efter hver hentning sorteres de modtagne data ved hjælp af Create_List().
        """
        try:
            url = f"{self.link}/api/incidents?$top=100&$skip=0"

            # Fortsæt med at hente ny data, så længe der findes en ny side
            while url:

                # Prøv at sende en request op til 3 gange, hvis statuskoden ikke er 200
                for attempt in range(1, 4):
                    response = requests.get(url, headers={"Authorization": f"Bearer {self.token}"})

                    if response.status_code != 200:
                        logging.warning(f"[Error] API returned {response.status_code} retrying attempt {attempt} of 3")

                        # Decode hvis vi får en easter egg
                        if response.status_code == 418:
                            print(f"\nEaster egg found: {base64.b64decode(response.text).decode('utf-8')}")
                    else:
                        break

                # Konverter API-svaret til en Python-dictionary, og vi gør det først her fordi vi sku få vores status_code
                self.response = response.json()

                # Beregn Hvor langt vi er kommet for vores Progress bar
                try:
                    self.percent = self.response["pagination"].get("skip") / self.response.get("@odata.count")
                except Exception as e:
                    pass

                # Beregn antallet af udfyldte og tomme symboler i vores statuslinjen
                filled = int(self.bar_length * self.percent)
                bar = "*" * filled + " " * (self.bar_length - filled)
                print(f"\rProgress: [{bar}]{round(self.percent * 100, 2)}%", end="", flush=True)

                # Opdel de hentede data i incidents, alerts og IOCs
                self.Create_List()

                # Check om API'et har en ny side med incidents.
                self.next_link = self.response.get("@odata.nextLink")

                if self.next_link:
                    # Sammensæt URL'en til næste side, og vent
                    url = f"{self.link}{self.next_link}"
                    time.sleep(2.5)
                else:
                    # Afslut løkken, når alle sider er blevet hentet.
                    url = 0

        except Exception as error:
            logging.exception(f"[Error] {error}")

    def Create_List(self):
        # Opdel de hentede data i tre lister
        for incident in self.response["value"]:

            # Gem hver incident oplysning om den aktuelle incident
            self.incidentlist.append([
                incident.get("incidentId"),
                incident.get("incidentName"),
                incident.get("severity", ""),
                incident.get("status", ""),
                incident.get("createdTime", ""),
                self.timestamp
            ])

            # Gennemgå alle alerts, der tilhører den aktuelle incident
            for alert in incident["alerts"]:

                # Gem alt data om alerten med incident ID
                self.alertlist.append([
                    alert.get("alertId", ""),
                    incident.get("incidentId", ""),
                    alert.get("machineId", ""),
                    alert.get("detectionSource", ""),
                    alert.get("firstActivity", ""),
                    self.timestamp
                ])

                # Hent alle entities som ny liste
                for entity_type, entity_values in alert["entities"].items():

                    # Gem hver entity som en separat IOC-List
                    for item in entity_values:
                        self.ioclist.append([
                            incident.get("incidentId", ""),
                            entity_type,
                            item,
                            self.timestamp
                        ])
import requests
import time;import datetime
import os
from dotenv import load_dotenv
import logging
import base64
class DataGrab:
    def __init__(self):
        load_dotenv(dotenv_path=".env")
        self.link = os.environ.get("link")
        self.email = os.environ.get("email")
        self.alertlist = []
        self.incidentlist = []
        self.ioclist = []
        self.timestamp = datetime.datetime.now().strftime("%d, %m. %Y %H:%M:%S")

    def get_token(self):
        try:
            self.token = requests.post(f"{self.link}/api/auth/token", json={"email":self.email}).json()["token"]
        except Exception as e:
            logging.error(f"[Key Error] {e}")

    def get_incidents(self):
        """
        Får alle pages fra vores API
        Efter hvert fetch sorter data med vores Create_List funktion
        """
        try:
            url = f"{self.link}/api/incidents?$top=100&$skip=0"
            #While the url is still valid, try 3 times in case we get any Status code that isnt 200 or 418(Prank)
            while url:
                for attempt in range(1,4):
                    response = requests.get(url,headers={"Authorization": f"Bearer {self.token}"})
                    if response.status_code != 200:
                        logging.warning(f"[Error] API returned {response.status_code} retrying attempt {attempt} of 3")
                        #Decode the message if status_code is 418
                        if response.status_code == 418:
                            print(f"\nEaster egg found: {base64.b64decode(response.text).decode("utf-8")}")
                    else:
                        break
                self.response = response.json()#Needs to swap to json here to recieve status code
                #Progress bar to not leave user with empty terminal for a minute
                try:
                    self.response["pagination"].get("skip")
                except Exception as e:
                    pass
                self.percent = self.response["pagination"].get("skip")/self.response.get("@odata.count")
                self.bar_length = 30
                #Calculate the amount of symbols that have to get written
                filled = int(self.bar_length * self.percent)
                #Make the bar variable with first the filled progress (*) and then the unfilled spaces
                bar = "*" * filled + " "* (self.bar_length - filled)
                print(f"\rProgress: [{bar}]{round(self.percent*100,2)}%", end="", flush=True)
                self.Create_List()
                self.next_link = self.response.get("@odata.nextLink")
                if self.next_link:
                    url = f"{self.link}{self.next_link}"
                    time.sleep(2.5)
                else:
                    url = 0
        except Exception as error:
            logging.exception(f"[Error] {error}")
    def Create_List(self):
        #Sort all the data into 3 lists and append them so we can have 3 full lists instead of executing many times with sql
        for incident in self.response["value"]:
            self.incidentlist.append([incident.get("incidentId"),
            incident.get("incidentName"),
            incident.get("severity",""),
            incident.get("status",""),
            incident.get("createdTime",""),
            self.timestamp])
            for alert in incident["alerts"]:
                self.alertlist.append([alert.get("alertId",""),
                incident.get("incidentId",""),
                alert.get("machineId",""),
                alert.get("detectionSource",""),
                alert.get("firstActivity",""),
                self.timestamp])
                for entity_type, entity_values in alert["entities"].items():
                    for item in entity_values:
                        self.ioclist.append([incident.get("incidentId",""),entity_type, item,self.timestamp])
from requests.adapters import HTTPAdapter, Retry
from typing import Optional
from pathlib import Path
import requests
import json

session = requests.Session()

retries = Retry(total=10, backoff_factor=30, status_forcelist=[500, 502, 503, 504])

session.mount('http://', HTTPAdapter(max_retries=retries))


# get the data from the guild website
def get_data(url: str) -> Optional[dict]:
    r = session.get(url)
    return r.json() if r else None

# save the data to a file
def save_formatted_data(data: dict, filename: str):
    with open(filename, 'w') as outfile:
        json.dump(data, outfile, indent=4)

# save a dictionary to csv file
def save_dictionary_to_csv(dictionary: dict, filename: str):
    # we want to print the csv in the format of: key, value
    with open(filename, 'w') as f:
        # write the headers, election ID and title
        f.write("Election ID,Title\n")
        for key in dictionary.keys():
            f.write("%s,%s\n" % (key, dictionary[key]))

def save_election_data_as_json(data: dict, filename: str):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)

# load every saved election, keyed by ID
def load_saved_elections(folder: str) -> dict[int, dict]:
    elections = {}
    for path in Path(folder).glob("*.json"):
        try:
            with open(path) as f:
                elections[int(path.stem)] = json.load(f)
        except ValueError:
            # not valid JSON, or not named after an ID
            print("[WARN] Skipped unreadable file " + str(path))
    return elections

# the guild website wipes the turnout figures of old elections, so check before overwriting a saved copy
def is_worse(old: dict, new: dict) -> bool:
    return (old["Eligible"] > 0 and new["Eligible"] == 0) or new["Voters"] < old["Voters"]
